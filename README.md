# Tips Hindawi University Assistant

A small RAG chatbot that answers questions from a university PDF guide.

```
Streamlit (your PC)  ->  ngrok  ->  FastAPI on Kaggle (FAISS + Mistral Nemo)
```

## 1. Start the server on Kaggle
1. Import `kaggle_server.ipynb`.
2. Turn on **GPU T4 x2** and **Internet**.
3. Attach the PDF dataset. If its path differs, edit `PDF_PATH`.
4. Under **Add-ons > Secrets**, add `NGROK_TOKEN` and `API_KEY` (any long random string).
5. Run all cells and copy the public URL. Keep the session running.

## 2. Run the app on your PC
```bash
pip install -r requirements.txt
streamlit run app.py
```
Paste the URL and API key in the sidebar, then ask a question.
