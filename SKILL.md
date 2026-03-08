---
name: feishu-set-share
description: |
  设置飞书文档分享权限为「互联网获得链接的人可访问」。

  当用户要求设置飞书文档分享权限、开放文档链接分享、让外部人员访问飞书文档时使用此 skill。

  触发示例：
  - "把这个飞书文档设置为公开分享"
  - "设置这个文档的链接分享权限"
  - "让互联网上的人可以通过链接访问这个文档"
  - "把这个文档分享给外部人员"

  前置条件：需要飞书自建应用的 App ID 和 App Secret，并开通 drive:permission 权限。
---

# 飞书文档分享权限设置

## 功能说明

将飞书云文档设置为「互联网获得链接的人可访问」，支持：
- 只读模式（默认）
- 可编辑模式

## 使用流程

### 1. 检查凭证

首先检查用户是否已配置飞书应用凭证：

```bash
# 检查环境变量
echo $FEISHU_APP_ID
echo $FEISHU_APP_SECRET
```

如果没有配置，询问用户获取：
- App ID
- App Secret

**注意**：凭证可以：
- 设置为环境变量 `FEISHU_APP_ID` 和 `FEISHU_APP_SECRET`
- 或者在每次调用时作为参数提供

### 2. 运行脚本

使用 skill 目录下的 Python 脚本：

```bash
python <skill-dir>/scripts/feishu_set_share.py \
  --document-url "<飞书文档URL>" \
  --app-id "<App ID>" \
  --app-secret "<App Secret>"
```

参数说明：
- `--document-url` / `-d`：飞书文档 URL（必需）
- `--app-id`：飞书应用 App ID（或环境变量 `FEISHU_APP_ID`）
- `--app-secret`：飞书应用 App Secret（或环境变量 `FEISHU_APP_SECRET`）
- `--editable` / `-e`：设置为可编辑（默认只读）

### 3. 解读结果

成功输出示例：
```
✅ 更新后的权限设置:
{
  "permission_public": {
    "link_share_entity": "anyone_readable",  # 已改为互联网可访问
    "external_access": true
  }
}

🎉 成功！文档已设置为公开分享
```

失败时检查：
- App ID / App Secret 是否正确
- 应用是否开通了 `drive:permission` 权限
- 应用是否已发布

## 支持的文档类型

| 类型 | URL 格式 |
|------|----------|
| 新版文档 | `https://xxx.feishu.cn/docx/xxx` |
| 旧版文档 | `https://xxx.feishu.cn/docs/xxx` |
| Wiki 文档 | `https://xxx.feishu.cn/wiki/xxx` |

## 权限值说明

| link_share_entity 值 | 含义 |
|---------------------|------|
| `anyone_readable` | 互联网获得链接的人可查看 |
| `anyone_editable` | 互联网获得链接的人可编辑 |
| `tenant_readable` | 组织内获得链接的人可查看 |
| `tenant_editable` | 组织内获得链接的人可编辑 |

## 前置条件

用户需要有飞书企业自建应用，并开通以下权限：
- `drive:permission` - 云文档权限管理
- `docs:permission:share` - 文档分享权限

如果用户没有应用，引导他们：
1. 访问飞书开放平台 https://open.feishu.cn
2. 创建企业自建应用
3. 开通权限并发布应用
4. 获取 App ID 和 App Secret
