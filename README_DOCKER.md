# 打包镜像（自己构建）

```bash
docker build -t coze-agent .
```

# 运行

```bash
# 方式1：docker run
docker run -d \
  -p 5000:5000 \
  -e COZE_WORKLOAD_IDENTITY_API_KEY="your-api-key" \
  -e COZE_INTEGRATION_MODEL_BASE_URL="https://ark.cn-beijing.volcengine.com" \
  --name coze-agent \
  coze-agent
```

```bash
# 方式2：docker-compose（修改 docker-compose.yml 里的 API Key）
docker-compose up -d
```

# 测试

```bash
curl http://localhost:5000/health
curl -X POST http://localhost:5000/stream_run \
  -H "Content-Type: application/json" \
  -d '{"type":"query","session_id":"1","message":"你好","content":{"query":{"prompt":[{"type":"text","content":{"text":"帮我分析一下户外帐篷这个品类"}}]}}}'
```

# 停止

```bash
docker stop coze-agent
docker rm coze-agent
```
