# Operational Runbook

## System Maintenance

### 1. Rotating Keys
- **API Keys**: Update `OPENAI_API_KEY` in `.env` or your secret manager (AWS Secrets Manager / Vault). Restart services to apply.
- **JWT Secrets**: Rotate `SECRET_KEY` periodically. Note that this will invalidate all existing user sessions.

### 2. Database Backups
- **Postgres**: Use `pg_dump` to backup metadata.
  ```bash
  docker-compose exec db pg_dump -U user medical_rag > backup.sql
  ```
- **Vector Index**: FAISS index is stored at `/app/data/faiss_index.bin`. Backup this file and the corresponding metadata pickle.

### 3. Compliance Audits
- **Access Logs**: Audit logs are written to `/app/data/audit.log` (mapped volume).
- **Review**: Check logs for `action="RAG_QUERY"` to monitor what users are asking.
- **PII Check**: Randomly sample ingested documents to verify PII redaction effectiveness.

### 4. Tuning Retrieval
- **Chunk Size**: Adjust `chunk_size` in `worker/utils/chunker.py` if context is too fragmented (default: 500 chars).
- **Top-K**: Adjust `k` in `api/core/agent.py` to retrieve more or fewer chunks (default: 5).

## Troubleshooting

### Worker Not Processing
- Check Redis connection: `docker-compose logs redis`
- Check Worker logs: `docker-compose logs worker`
- Ensure `celery` process is running.

### Low Quality Answers
- Check `evaluation_results.json` after running `python evaluation/evaluate_rag.py`.
- Verify that the relevant information exists in the source text (OCR quality check).
- Adjust System Prompt in `api/core/agent.py`.
