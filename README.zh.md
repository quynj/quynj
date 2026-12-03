<p align="center">
  <img src="./profile.gif" alt="quynj 个人主页" width="1000" />
</p>

# GitHub 个人主页 GIF

本项目使用 GitHub 公开个人资料生成 CRT 风格的动态 GIF。

## 配置

编辑 `config/profile.json`：

```json
{
  "github": "你的 GitHub 用户名",
  "language": ["Python", "TypeScript"],
  "skills": ["后端", "前端"]
}
```

`github` 为必填项；`language` 和 `skills` 是可选列表，会显示在动画中。头像、显示名称、公开仓库数、关注者和正在关注的人数会从 GitHub API 获取。

## 在本地生成

需要 Python 3.12 或更高版本：

```bash
python3 -m pip install -r requirements.txt
python3 src/generator.py
```

生成的 GIF 位于 `dist/profile.gif`。获取公开资料无需 token；如果遇到 GitHub API 速率限制，可在运行前设置 `GH_TOKEN`。

## 使用 GitHub Actions 发布

在 `source` 分支编辑 `config/profile.json` 并推送更改。工作流会生成 GIF，并将 README 和 GIF 发布到 `main` 分支。
`main` 分支的个人主页 README 只展示生成的 GIF；项目说明保留在 `source` 分支。

要自动发布，请在仓库设置中启用 Actions，并添加名为 `PUBLISH_TOKEN` 的仓库 Actions Secret。使用仅授权此仓库的 Fine-grained token，并授予 **Contents: Read and write** 与 **Workflows: Read and write** 权限。

## 参考

视觉设计参考：[yetone](https://github.com/yetone/yetone)。
