from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "secreto_mundial_yugioh_2026"

# === 1. INICIALIZACIÓN DE LA BASE DE DATOS ===
def init_db():
    conn = sqlite3.connect("torneo.db")
    cursor = conn.cursor()
    
    # Tabla 1: Duelistas (Acepta IDs con guiones como 840-161-967)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS duelistas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            deck TEXT NOT NULL,
            categoria TEXT NOT NULL,
            id_duelista TEXT NOT NULL UNIQUE,
            pago TEXT DEFAULT 'No'
        )
    """)

    # Tabla 2: Jueces (Staff Mundial)
    cursor.execute("CREATE TABLE IF NOT EXISTS jueces (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL, rango TEXT NOT NULL)")

    # Tabla 3: Premios Mundiales
    cursor.execute("CREATE TABLE IF NOT EXISTS premios (id INTEGER PRIMARY KEY AUTOINCREMENT, puesto TEXT NOT NULL, descripcion TEXT NOT NULL)")

    # Tabla 4: Rondas
    cursor.execute("CREATE TABLE IF NOT EXISTS rondas (id INTEGER PRIMARY KEY AUTOINCREMENT, numero_ronda INTEGER, mesa INTEGER, resultado TEXT)")

    conn.commit()
    conn.close()

init_db()

# === 2. RUTAS DE NAVEGACIÓN ===

@app.route('/')
def index():
    conn = sqlite3.connect("torneo.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM duelistas")
    inscritos = cursor.fetchall()
    conn.close()
    return render_template('index.html', inscritos=inscritos)

@app.route('/registro')
def registro():
    return render_template('registro.html')

@app.route('/gestion_staff')
def gestion_staff():
    conn = sqlite3.connect("torneo.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM jueces")
    jueces = cursor.fetchall()
    cursor.execute("SELECT * FROM premios")
    premios = cursor.fetchall()
    conn.close()
    return render_template('staff.html', jueces=jueces, premios=premios)

# === 3. RUTAS DE ACCIÓN (GUARDAR Y ELIMINAR) ===

@app.route('/save_duelista', methods=['POST'])
def save_duelista():
    nombre, deck = request.form['nombre'], request.form['deck']
    categoria, id_duelista = request.form['categoria'], request.form['id_duelista']
    pago = request.form.get('pago', 'No')
    try:
        conn = sqlite3.connect("torneo.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO duelistas (nombre, deck, categoria, id_duelista, pago) VALUES (?, ?, ?, ?, ?)",
                       (nombre, deck, categoria, id_duelista, pago))
        conn.commit()
        conn.close()
        flash("¡Duelista registrado en el TORNEO MUNDIAL 2026!")
    except:
        flash("Error: El ID ya existe o hubo un problema.")
    return redirect(url_for('index'))

@app.route('/save_juez', methods=['POST'])
def save_juez():
    nombre, rango = request.form['nombre'], request.form['rango']
    conn = sqlite3.connect("torneo.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO jueces (nombre, rango) VALUES (?, ?)", (nombre, rango))
    conn.commit()
    conn.close()
    return redirect(url_for('gestion_staff'))

@app.route('/save_premio', methods=['POST'])
def save_premio():
    puesto, desc = request.form['puesto'], request.form['descripcion']
    conn = sqlite3.connect("torneo.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO premios (puesto, descripcion) VALUES (?, ?)", (puesto, desc))
    conn.commit()
    conn.close()
    return redirect(url_for('gestion_staff'))

@app.route('/delete/<int:id>')
def delete(id):
    conn = sqlite3.connect("torneo.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM duelistas WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)