# 飞书文档分享权限设置 Skill

一个 Claude Code Skill，用于将飞书云文档设置为「互联网获得链接的人可访问」。

## 功能

- 🚀 一键设置文档公开分享
- 📖 支持只读/可编辑两种模式
- 🔗 支持多种文档类型（docx、docs、wiki）

## 前置条件

1. **飞书企业自建应用**
   - 访问 [飞书开放平台](https://open.feishu.cn) 创建应用
   - 开通权限：`drive:permission`、`docs:permission:share`
   - 发布应用

2. **获取凭证**
   - App ID（格式：`cli_xxx`）
   - App Secret

## 安装

### 方式一：直接使用脚本

```bash
# 克隆仓库
git clone https://github.com/YOUR_USERNAME/feishu-share-skill.git

# 配置环境变量
export FEISHU_APP_ID="cli_xxx"
export FEISHU_APP_SECRET="xxx"

# 运行
python feishu-share-skill/scripts/feishu_set_share.py \
  --document-url "https://my.feishu.cn/docx/xxx"
```

### 方式二：作为 Claude Code Skill 安装

```bash
# 复制到 Claude Code skills 目录
cp -r feishu-share-skill ~/.claude/skills/

# 配置环境变量（添加到 ~/.zshrc 或 ~/.bashrc）
echo 'export FEISHU_APP_ID="cli_xxx"' >> ~/.zshrc
echo 'export FEISHU_APP_SECRET="xxx"' >> ~/.zshrc
source ~/.zshrc
```

## 使用方法

### 命令行

```bash
# 设置为只读（默认）
python feishu_set_share.py -d "https://my.feishu.cn/docx/xxx"

# 设置为可编辑
python feishu_set_share.py -d "https://my.feishu.cn/docx/xxx" -e

# 使用命令行凭证
python feishu_set_share.py \
  -d "https://my.feishu.cn/docx/xxx" \
  --app-id "cli_xxx" \
  --app-secret "xxx"
```

### Claude Code 中使用

安装后，直接对 Claude 说：

- 「把这个飞书文档设置为公开分享：https://my.feishu.cn/docx/xxx」
- 「设置这个文档的链接分享权限」
- 「让互联网上的人可以通过链接访问这个文档」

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

## 项目结构

```
feishu-share-skill/
├── SKILL.md                    # Claude Code Skill 定义
├── README.md                   # 说明文档
├── scripts/
│   └── feishu_set_share.py    # 核心脚本
└── LICENSE                     # MIT License
```

## 常见问题

### 1. 获取 tenant_access_token 失败

- 检查 App ID 和 App Secret 是否正确
- 确认应用已发布

### 2. 更新文档权限失败

- 确认应用开通了 `drive:permission` 权限
- 确认文档所有者所在租户已安装该应用

### 3. 权限设置未生效

- 检查文档是否有权限继承（从文件夹继承）
- 尝试在飞书客户端手动确认权限设置

## API 参考

本项目使用飞书开放平台以下 API：

- [获取 tenant_access_token](https://open.feishu.cn/document/server-docs/authentication-management/access-token/tenant_access_token_internal)
- [获取文档权限设置](https://open.feishu.cn/document/server-docs/docs/drive/permission-public/permission-public-get)
- [更新文档权限设置](https://open.feishu.cn/document/server-docs/docs/drive/permission-public/permission-public-update)

## License

MIT License
