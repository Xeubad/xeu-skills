# GitHub Actions 发版形态

记录日期 `2026-12-10`。用于设计桌面应用的发版流程，或诊断 Release 已出现但安装包未齐、Actions 没触发、草稿未公开等问题。

## 先定公开时机

| 用户看到的效果 | 工作流结构 | 适用场景 |
|---|---|---|
| 正式版公开时，安装包和更新资源已经齐备 | 新版本进入 `main`、推送版本 tag 或手动运行 → 构建和测试 → 核验草稿资产 → 公开 | 桌面应用和自动更新通道。需要人工核对说明时可停在草稿 |
| Release 说明先公开，安装包随后补齐 | 公开 Release 时先设 `--latest=false` → `release: published` 触发打包 → 上传核心资产 → 标记 `Latest` | 能接受 Release 列表短暂出现缺少安装包的版本 |
| 测试版单独发布，稳定版用户继续收到正式版 | 从开发分支定时或手动构建 → 发布为 prerelease → 上传独立通道的更新清单 | 客户端已经实现通道选择，测试版用户主动加入 |

## DS-Bot 的实际链路

- `Cut Release` 可以从手动运行准备版本、检查发布条件并创建发布 PR。启用 `auto_publish` 时，在检查通过后合并发布 PR，使用单独配置的发布凭据公开 Release，并暂缓标记 `Latest`。[Cut Release 工作流](https://github.com/Fei-Craft/DS-Bot/blob/main/.github/workflows/cut-release.yml)
- `Release` 监听 `release: published`。它核对提交与版本，运行 npm 发布和各平台构建，上传核心安装包、校验和及更新清单，更新下载表，再把正式版标为 `Latest`。Intel Mac 安装包在后续任务补齐。[v0.4.9 当轮工作流](https://github.com/Fei-Craft/DS-Bot/blob/26ea17e6f12b216b5e9c3ddc1e78042bd3cc3a70/.github/workflows/release.yml#L749)
- `v0.4.9` 在 `2026-12-09 11:15:48`（UTC+8）公开。稳定版更新清单约 10 分钟后上传，Intel Mac 压缩包约 19 分钟后上传。单独推送 tag 与公开 Release 是不同的 GitHub 事件。[公开发行版](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.9) · [成功的 Actions 运行](https://github.com/Fei-Craft/DS-Bot/actions/runs/48219539136)
- `Alpha Release` 从 `dev` 定时或手动运行。alpha 作为 prerelease 发布，使用 `alpha.yml`、`alpha-linux.yml` 等通道清单，保留原来的稳定版 `Latest`。[Alpha 工作流](https://github.com/Fei-Craft/DS-Bot/blob/main/.github/workflows/alpha-release.yml)

## 迁移到自己的仓库

1. **选触发方式。** 核对 `on`、分支、tag 模式、版本文件路径和实际运行事件。需要从上游工作流公开 Release 后再触发下游时，默认 `GITHUB_TOKEN` 产生的公开事件不会触发下游 `release: published` 工作流。可按仓库权限配置 GitHub App 安装令牌或 PAT。把打包和公开放在同一个 workflow 时，通常由公开 job 的 `contents: write` 完成。[GitHub 触发规则](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow#triggering-a-workflow-from-a-workflow)
2. **核对版本和来源。** 对齐应用版本、tag 和目标 commit。稳定版按项目约定核对默认分支历史。手动重跑时核对选中的 ref，避免把当前分支产物上传到旧版本。
3. **明确公开条件。** 列出必需平台、测试、安装包、签名和更新清单。可选平台单独处理。使用草稿收集资产时，先确认每个必需构建通过、资产属于同一版本，再由人工或依赖全部必需 job 的 `publish` 公开。
4. **回查结果。** 在 Actions 核对该 tag 的运行与结论，再核对 Release 的 `draft`、`prerelease`、资产和 `Latest` 状态。桌面应用额外检查稳定版或测试版更新清单中的下载链接和签名是否对应实际安装包。

| 看到的结果 | 先查哪里 |
|---|---|
| 推了 tag，Actions 没运行 | 工作流监听的是 tag push 还是 `release: published`，tag 是否匹配，workflow 是否启用，操作用了哪个凭据 |
| 草稿只有部分资产 | 找第一个失败的必需 job 和步骤。MyGo 的 `v0.0.60-0.0.15` 首轮已建草稿，Windows 在 `Patch mygo` 失败，尚未进入测试和安装包上传。[失败运行](https://github.com/Xeubad/oh-mygo-music/actions/runs/48347367360/job/148458404404) |
| Actions 全绿，仍显示 Draft | 看工作流是否只有建草稿和上传步骤，以及是否有显式公开步骤。MyGo 当轮配置把公开留给人工确认。[当轮 YAML](https://github.com/Xeubad/oh-mygo-music/blob/75c852d8e8331bf497910b26d1b3703690578fe2/.github/workflows/release.yml) |
| Release 公开了，仍缺少部分安装包 | 查看是否先公开后构建，以及缺失资产属于必需平台还是异步补包 |

完整资产到齐再自动公开的可对照实现是 codeg fork。推送匹配的 `-xeu` tag 后构建，待必需任务通过再公开。采用这个形态时沿用各项目已有的版本来源、测试和发布权限约定。[codeg fork 成功运行](https://github.com/Xeubad/codeg/actions/runs/47656921506)
