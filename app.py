from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "clave_secreta_123"  # Necesario para los mensajes flash

def obtener_conexion():
    return sqlite3.connect("tareas.db")

def crear_tabla():
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tareas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            descripcion TEXT NOT NULL,
            completada INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()

@app.route('/')
def index():
    filtro = request.args.get('filtro', 'todas')
    conn = obtener_conexion()
    cursor = conn.cursor()

    if filtro == 'pendientes':
        cursor.execute("SELECT id, descripcion, completada FROM tareas WHERE completada = 0 ORDER BY id DESC")
    elif filtro == 'completadas':
        cursor.execute("SELECT id, descripcion, completada FROM tareas WHERE completada = 1 ORDER BY id DESC")
    else:
        cursor.execute("SELECT id, descripcion, completada FROM tareas ORDER BY id DESC")

    tareas = cursor.fetchall()
    conn.close()
    return render_template('index.html', tareas=tareas, filtro=filtro)


@app.route('/agregar', methods=['POST'])
def agregar():
    descripcion = request.form.get('tarea')
    if descripcion:
        conn = obtener_conexion()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO tareas (descripcion) VALUES (?)", (descripcion,))
        conn.commit()
        conn.close()
        flash("✅ Tarea agregada con éxito.")
    return redirect(url_for('index'))

@app.route('/eliminar/<int:id>')
def eliminar(id):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tareas WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash("🗑️ Tarea eliminada.")
    return redirect(url_for('index'))

@app.route('/completar/<int:id>')
def completar(id):
    conn = obtener_conexion()
    cursor = conn.cursor()
    # Alternar entre completada y no completada
    cursor.execute("UPDATE tareas SET completada = CASE completada WHEN 0 THEN 1 ELSE 0 END WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash("Estado de la tarea actualizado.")
    return redirect(url_for('index'))


if __name__ == '__main__':
    crear_tabla()
    app.run(debug=True)

