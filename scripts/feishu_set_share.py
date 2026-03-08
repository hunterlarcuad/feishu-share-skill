#!/usr/bin/env python3
"""
飞书文档分享权限设置工具

功能：将飞书文档设置为"互联网获得链接的人可访问"

前置条件：
1. 在飞书开放平台创建自建应用
2. 开通权限：drive:permission, docs:permission:share
3. 获取 App ID 和 App Secret
4. 将应用发布并获取 tenant_access_token

使用方法：
    python feishu_set_share.py --document-url "https://my.feishu.cn/docx/xxx" --app-id "xxx" --app-secret "xxx"

环境变量方式：
    export FEISHU_APP_ID="cli_xxx"
    export FEISHU_APP_SECRET="xxx"
    python feishu_set_share.py --document-url "https://my.feishu.cn/docx/xxx"
"""

import argparse
import json
import os
import re
import requests
from typing import Optional, Tuple


class FeishuPermissionClient:
    """飞书文档权限管理客户端"""

    BASE_URL = "https://open.feishu.cn"

    def __init__(self, app_id: str, app_secret: str):
        self.app_id = app_id
        self.app_secret = app_secret
        self._tenant_access_token: Optional[str] = None

    def get_tenant_access_token(self) -> str:
        """
        获取 tenant_access_token（应用访问凭证）

        文档：https://open.feishu.cn/document/server-docs/authentication-management/access-token/tenant_access_token_internal
        """
        url = f"{self.BASE_URL}/open-apis/auth/v3/tenant_access_token/internal"
        payload = {
            "app_id": self.app_id,
            "app_secret": self.app_secret
        }
        headers = {"Content-Type": "application/json; charset=utf-8"}

        response = requests.post(url, json=payload, headers=headers)
        result = response.json()

        if result.get("code") != 0:
            raise Exception(f"获取 tenant_access_token 失败: {result}")

        self._tenant_access_token = result.get("tenant_access_token")
        return self._tenant_access_token

    @property
    def access_token(self) -> str:
        """获取访问令牌（自动刷新）"""
        if not self._tenant_access_token:
            return self.get_tenant_access_token()
        return self._tenant_access_token

    def get_headers(self) -> dict:
        """构建请求头"""
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json; charset=utf-8"
        }

    def extract_document_token(self, document_url: str) -> Tuple[str, str]:
        """
        从飞书文档 URL 中提取 token 和类型

        Returns:
            (token, doc_type) 例如 ("LZxzdrntBonrkfxJMPDca5wpnfb", "docx")
        """
        # 支持多种 URL 格式
        # https://my.feishu.cn/docx/LZxzdrntBonrkfxJMPDca5wpnfb
        # https://my.feishu.cn/docs/LZxzdrntBonrkfxJMPDca5wpnfb
        # https://xxx.feishu.cn/wiki/xxx

        # 匹配 docx 类型
        match = re.search(r'/docx/([a-zA-Z0-9]+)', document_url)
        if match:
            return match.group(1), "docx"

        # 匹配 docs 类型
        match = re.search(r'/docs/([a-zA-Z0-9]+)', document_url)
        if match:
            return match.group(1), "doc"

        # 匹配 wiki 类型
        match = re.search(r'/wiki/([a-zA-Z0-9]+)', document_url)
        if match:
            return match.group(1), "wiki"

        # 直接作为 token 使用
        return document_url, "docx"

    def get_document_permissions(self, token: str, doc_type: str = "docx") -> dict:
        """
        获取文档当前的权限设置

        文档：https://open.feishu.cn/document/server-docs/docs/drive/permission-public/permission-public-get
        """
        url = f"{self.BASE_URL}/open-apis/drive/v1/permissions/{token}/public"

        params = {
            "type": doc_type,
            "need_ownership": "false"
        }

        response = requests.get(url, headers=self.get_headers(), params=params)
        result = response.json()

        if result.get("code") != 0:
            raise Exception(f"获取文档权限失败: {result}")

        return result.get("data", {})

    def update_document_share_settings(
        self,
        token: str,
        doc_type: str = "docx",
        link_share_entity: str = "anyone_readable",
        external_access: bool = True,
        allow_comment: bool = True,
        allow_copy: bool = True
    ) -> dict:
        """
        更新文档分享设置

        参数说明：
        - token: 文档 token
        - doc_type: 文档类型 (docx, doc, sheet, etc.)
        - link_share_entity: 链接分享设置
            - "anyone_readable": 获得链接的任何人可查看
            - "anyone_editable": 获得链接的任何人可编辑
            - "tenant_readable": 组织内获得链接的人可查看
            - "tenant_editable": 组织内获得链接的人可编辑
        - external_access: 是否允许分享到组织外
        - allow_comment: 是否允许评论
        - allow_copy: 是否允许复制/下载

        文档：https://open.feishu.cn/document/server-docs/docs/drive/permission-public/permission-public-update
        """
        url = f"{self.BASE_URL}/open-apis/drive/v1/permissions/{token}/public"

        # 构建请求参数 - type 放在 query params
        params = {"type": doc_type}

        # 请求体只包含需要更新的字段
        payload = {
            "link_share_entity": link_share_entity,
            "external_access": external_access,
            "comment_entity": "anyone_can_view" if allow_comment else "anyone_can_edit",
            "security_entity": "anyone_can_view" if allow_copy else "anyone_can_edit"
        }

        response = requests.patch(url, headers=self.get_headers(), params=params, json=payload)
        result = response.json()

        if result.get("code") != 0:
            raise Exception(f"更新文档权限失败: {result}")

        return result.get("data", {})

    def set_public_share(self, document_url: str, editable: bool = False) -> dict:
        """
        一键设置为"互联网获得链接的人可访问"

        Args:
            document_url: 飞书文档 URL
            editable: 是否可编辑（默认只读）

        Returns:
            更新结果
        """
        # 提取文档 token
        token, doc_type = self.extract_document_token(document_url)

        print(f"📄 文档 Token: {token}")
        print(f"📁 文档类型: {doc_type}")

        # 获取当前权限设置
        print("\n🔍 当前权限设置:")
        current_perms = self.get_document_permissions(token, doc_type)
        print(json.dumps(current_perms, indent=2, ensure_ascii=False))

        # 设置新权限
        link_share = "anyone_editable" if editable else "anyone_readable"
        print(f"\n🚀 正在设置为「互联网获得链接的人{'可编辑' if editable else '可查看'}」...")

        result = self.update_document_share_settings(
            token=token,
            doc_type=doc_type,
            link_share_entity=link_share,
            external_access=True
        )

        # 获取更新后的权限设置确认
        print("\n✅ 更新后的权限设置:")
        new_perms = self.get_document_permissions(token, doc_type)
        print(json.dumps(new_perms, indent=2, ensure_ascii=False))

        return {
            "success": True,
            "token": token,
            "document_url": document_url,
            "new_permissions": new_perms
        }


def main():
    parser = argparse.ArgumentParser(
        description="设置飞书文档为「互联网获得链接的人可访问」",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 设置为只读（默认）
  python feishu_set_share.py --document-url "https://my.feishu.cn/docx/xxx" --app-id "cli_xxx" --app-secret "xxx"

  # 设置为可编辑
  python feishu_set_share.py --document-url "https://my.feishu.cn/docx/xxx" --app-id "cli_xxx" --app-secret "xxx" --editable

环境变量方式:
  export FEISHU_APP_ID="cli_xxx"
  export FEISHU_APP_SECRET="xxx"
  python feishu_set_share.py --document-url "https://my.feishu.cn/docx/xxx"
        """
    )

    parser.add_argument(
        "--document-url", "-d",
        required=True,
        help="飞书文档 URL，例如 https://my.feishu.cn/docx/xxx"
    )

    parser.add_argument(
        "--app-id",
        help="飞书应用 App ID（也可通过 FEISHU_APP_ID 环境变量设置）"
    )

    parser.add_argument(
        "--app-secret",
        help="飞书应用 App Secret（也可通过 FEISHU_APP_SECRET 环境变量设置）"
    )

    parser.add_argument(
        "--editable", "-e",
        action="store_true",
        help="设置为可编辑（默认只读）"
    )

    args = parser.parse_args()

    # 从参数或环境变量获取凭证
    app_id = args.app_id or os.environ.get("FEISHU_APP_ID")
    app_secret = args.app_secret or os.environ.get("FEISHU_APP_SECRET")

    if not app_id or not app_secret:
        print("❌ 错误：请提供 App ID 和 App Secret")
        print("   方式1: 命令行参数 --app-id 和 --app-secret")
        print("   方式2: 环境变量 FEISHU_APP_ID 和 FEISHU_APP_SECRET")
        exit(1)

    try:
        client = FeishuPermissionClient(app_id, app_secret)
        result = client.set_public_share(args.document_url, editable=args.editable)
        print(f"\n🎉 成功！文档已设置为公开分享")
        print(f"📎 分享链接: {args.document_url}")

    except Exception as e:
        print(f"\n❌ 操作失败: {e}")
        exit(1)


if __name__ == "__main__":
    main()
