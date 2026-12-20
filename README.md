# llm-quota

**一条命令查清多家 LLM 厂商的余额和额度。零依赖。**

`llm-quota` 是单文件 Python 脚本：DeepSeek、Kimi（Moonshot）、MiniMax、智谱、SiliconFlow、OpenRouter 各查一次，也支持任意自定义端点。API Key 只从环境变量读取，不会打印、不会落盘。

## 快速开始

```bash
export DEEPSEEK_API_KEY="sk-..."
export MOONSHOT_API_KEY="sk-..."

python3 llm_quota.py deepseek moonshot     # 查指定厂商
python3 llm_quota.py all                   # 查所有已配置的厂商
python3 llm_quota.py --json all            # 输出原始 JSON
```

## 自定义端点

中转站没有现成适配？用 `--custom` 按字段路径取值：

```bash
python3 llm_quota.py --custom my-gateway \
  --url https://api.example.com/v1/user/info \
  --key sk-... --field data.balance
```

## 内置厂商

| 厂商 | 端点 | 读取 |
|---|---|---|
| DeepSeek | `/user/balance` | 总额 / 赠送额 |
| Moonshot | `/v1/users/me/balance` | 可用 / 总额 |
| MiniMax | `/v1/token_plan/remains` | 各模型剩余额度 |
| 智谱 GLM | `/api/monitor/usage/quota/limit` | 各模型 remain/limit |
| SiliconFlow | `/v1/user/info` | 余额 |
| OpenRouter | `/api/v1/auth/key` | 用量 / 上限 |

## Notes

- Python 3.10+，仅标准库
- 厂商接口字段变动时，内置解析可能需要更新；`--custom` 是兜底方案

## License

MIT

## Related

Part of a zero-dependency tool family by [@sd5622](https://github.com/sd5622): [oai-probe](https://github.com/sd5622/oai-probe) · [llm-quota](https://github.com/sd5622/llm-quota) · [star-report](https://github.com/sd5622/star-report) · [key-pool](https://github.com/sd5622/key-pool) · [header-scan](https://github.com/sd5622/header-scan) · [json-diff](https://github.com/sd5622/json-diff) · [md-link-check](https://github.com/sd5622/md-link-check) · [ua-parser](https://github.com/sd5622/ua-parser) · [jwt-tool](https://github.com/sd5622/jwt-tool) · [hash-tool](https://github.com/sd5622/hash-tool)
