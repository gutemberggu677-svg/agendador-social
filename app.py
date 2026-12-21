from flask import Flask, request, jsonify
from apscheduler.schedulers.background import BackgroundScheduler
import sqlite3
from datetime import datetime

app = Flask(__name__)
scheduler = BackgroundScheduler()

# Cria banco de dados se não existir
def init_db():
    conn = sqlite3.connect("posts.db")
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        rede TEXT,
        mensagem TEXT,
        horario TEXT,
        publicado INTEGER DEFAULT 0
    )""")
    conn.commit()
    conn.close()

def verificar_posts():
    """Roda a cada 60 segundos e publica o que estiver na hora"""
    agora = datetime.now().strftime("%Y-%m-%d %H:%M")
    conn = sqlite3.connect("posts.db")
    c = conn.cursor()
    c.execute("SELECT id, rede, mensagem FROM posts WHERE horario = ? AND publicado = 0", (agora,))
    filas = c.fetchall()
    for post in filas:
        print(f"📢 Publicando no {post[1]}: {post[2]}")
        # Aqui você coloca a chamada da API da rede social
        c.execute("UPDATE posts SET publicado = 1 WHERE id = ?", (post[0],))
    conn.commit()
    conn.close()

@app.route("/")
def home():
    return "✅ Agendador está rodando na nuvem!"

@app.route("/agendar", methods=["POST"])
def agendar():
    dados = request.json
    rede = dados.get("rede")
    mensagem = dados.get("mensagem")
    horario = dados.get("horario")  # formato: 2025-01-15 14:30
    
    conn = sqlite3.connect("posts.db")
    c = conn.cursor()
    c.execute("INSERT INTO posts (rede, mensagem, horario) VALUES (?, ?, ?)", 
              (rede, mensagem, horario))
    conn.commit()
    conn.close()
    return jsonify({"status": "agendado com sucesso"})

if __name__ == "__main__":
    init_db()
    scheduler.add_job(verificar_posts, 'interval', seconds=60)
    scheduler.start()
    app.run(host="0.0.0.0", port=8000)