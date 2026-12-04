---
title: Docwise API
emoji: 📄
colorFrom: indigo
colorTo: purple
sdk: docker
app_port: 7860
---

# Docwise

AI-powered PDF Question-Answering (RAG) application built with **React + Vite**, **FastAPI**, **ChromaDB**, **Sentence Transformers (`all-MiniLM-L6-v2`)**, and **Groq (`llama-3.1-8b-instant`)**.

## Architecture
- **Frontend (`frontend/`)**: React + Vite SPA (deployable on Vercel).
- **Backend (root)**: FastAPI + ChromaDB + Sentence Transformers API (deployable on Hugging Face Spaces via Docker on port `7860`).
