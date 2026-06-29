## AI Cloud Cost Detective - Request Flow

```
①  User ─·─·─► React ─·─·─► FastAPI Auth ─·─·─► JWT (AWS RDS)

②  User selects Resource Group ─·─·─► Python Backend

③  Python ─·─·─► AWS CLI ─·─·─► Fetches all resources in Region

④  Python ─·─·─► FastAPI WebSocket ─·─·─► React (live progress)

⑤  Python ─·─·─► Gemini API ─·─·─► Cost analysis

⑥  Python ─·─·─► AWS RDS ─·─·─► Stores analysis history

⑦  React ◄·─·─·─ Final report with suggestions & fixes
```