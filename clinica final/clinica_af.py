import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import mysql.connector
from fpdf import FPDF
from mysql.connector import Error

# Conexión a la base de datos
def conectar_bd():
    try:
        conexion = mysql.connector.connect(
            host='localhost',
            database='CLINICA',
            user='root',
            password='123123'
        )
        return conexion
    except Error as e:
        print(f"Error al conectar con la base de datos: {e}")
        return None

# Función modular para generar informes
def generar_informe(tipo_informe):
    conexion = conectar_bd()
    if conexion is not None:
        cursor = conexion.cursor()

        # Definir la consulta SQL y el nombre del informe según el tipo
        if tipo_informe == "camas_ocupadas":
            cursor.execute("SELECT habitacion, cama FROM MOVIMIENTOS WHERE fecha_alta IS NULL")
            resultados = cursor.fetchall()
            titulo = "Informe de Camas Ocupadas"
            nombre_pdf = "informe_camas_ocupadas.pdf"
            encabezados = ["Habitación", "Cama"]
            datos = [(row[0], row[1]) for row in resultados]

        elif tipo_informe == "pacientes_por_medico":
            cursor.execute("""
                SELECT m.apellido, m.nombre, COUNT(p.codigo)
                FROM MOVIMIENTOS mo
                JOIN MEDICO m ON mo.codigo_medico = m.codigo
                JOIN PACIENTE p ON mo.codigo_paciente = p.codigo
                GROUP BY m.codigo
            """)
            resultados = cursor.fetchall()
            titulo = "Informe de Pacientes por Médico"
            nombre_pdf = "informe_pacientes_por_medico.pdf"
            encabezados = ["Apellido", "Nombre", "Pacientes"]
            datos = [(row[0], row[1], row[2]) for row in resultados]

        elif tipo_informe == "pacientes_ingresados_fechas":
            fecha_inicio = simpledialog.askstring("Fecha de Inicio", "Ingrese la fecha de inicio (YYYY-MM-DD):")
            fecha_fin = simpledialog.askstring("Fecha de Fin", "Ingrese la fecha de fin (YYYY-MM-DD):")
            cursor.execute("""
                SELECT p.apellido, p.nombre, m.fecha_ingreso
                FROM PACIENTE p
                JOIN MOVIMIENTOS m ON p.codigo = m.codigo_paciente
                WHERE m.fecha_ingreso BETWEEN %s AND %s
            """, (fecha_inicio, fecha_fin))
            resultados = cursor.fetchall()
            titulo = "Informe de Pacientes Ingresados entre Fechas"
            nombre_pdf = "informe_pacientes_ingresados_fechas.pdf"
            encabezados = ["Apellido", "Nombre", "Fecha de Ingreso"]
            datos = [(row[0], row[1], row[2]) for row in resultados]

        elif tipo_informe == "pacientes_alta_fechas":
            fecha_inicio = simpledialog.askstring("Fecha de Inicio", "Ingrese la fecha de inicio (YYYY-MM-DD):")
            fecha_fin = simpledialog.askstring("Fecha de Fin", "Ingrese la fecha de fin (YYYY-MM-DD):")
            cursor.execute("""
                SELECT p.apellido, p.nombre, m.fecha_alta
                FROM PACIENTE p
                JOIN MOVIMIENTOS m ON p.codigo = m.codigo_paciente
                WHERE m.fecha_alta BETWEEN %s AND %s
            """, (fecha_inicio, fecha_fin))
            resultados = cursor.fetchall()
            titulo = "Informe de Pacientes con Alta entre Fechas"
            nombre_pdf = "informe_pacientes_alta_fechas.pdf"
            encabezados = ["Apellido", "Nombre", "Fecha de Alta"]
            datos = [(row[0], row[1], row[2]) for row in resultados]

        elif tipo_informe == "pacientes_multiples_ingresos":
            cursor.execute("""
                SELECT p.apellido, p.nombre, COUNT(m.codigo_paciente) as ingresos
                FROM PACIENTE p
                JOIN MOVIMIENTOS m ON p.codigo = m.codigo_paciente
                GROUP BY p.codigo
                HAVING ingresos > 1
            """)
            resultados = cursor.fetchall()
            titulo = "Informe de Pacientes con Múltiples Ingresos"
            nombre_pdf = "informe_pacientes_multiples_ingresos.pdf"
            encabezados = ["Apellido", "Nombre", "Ingresos"]
            datos = [(row[0], row[1], row[2]) for row in resultados]

        elif tipo_informe == "medicos_por_codigo":
            cursor.execute("SELECT codigo, apellido, nombre, especialidad FROM MEDICO ORDER BY codigo")
            resultados = cursor.fetchall()
            titulo = "Informe de Médicos por Código"
            nombre_pdf = "informe_medicos_por_codigo.pdf"
            encabezados = ["Código", "Apellido", "Nombre", "Especialidad"]
            datos = [(row[0], row[1], row[2], row[3]) for row in resultados]

        elif tipo_informe == "medicos_por_apellido_nombre":
            cursor.execute("SELECT codigo, apellido, nombre, especialidad FROM MEDICO ORDER BY apellido, nombre")
            resultados = cursor.fetchall()
            titulo = "Informe de Médicos por Apellido y Nombre"
            nombre_pdf = "informe_medicos_por_apellido_nombre.pdf"
            encabezados = ["Código", "Apellido", "Nombre", "Especialidad"]
            datos = [(row[0], row[1], row[2], row[3]) for row in resultados]

        elif tipo_informe == "medicos_por_especialidad":
            cursor.execute("SELECT codigo, apellido, nombre, especialidad FROM MEDICO ORDER BY especialidad")
            resultados = cursor.fetchall()
            titulo = "Informe de Médicos por Especialidad"
            nombre_pdf = "informe_medicos_por_especialidad.pdf"
            encabezados = ["Código", "Apellido", "Nombre", "Especialidad"]
            datos = [(row[0], row[1], row[2], row[3]) for row in resultados]

        else:
            print("Tipo de informe no reconocido.")
            return

        conexion.close()

        # Crear el PDF
        pdf = FPDF()
        pdf.add_page()

        # Agregar título
        pdf.set_font("Arial", size=12)
        pdf.cell(200, 10, txt=titulo, ln=True, align='C')

        # Agregar encabezados
        pdf.set_font("Arial", size=10)
        for encabezado in encabezados:
            pdf.cell(40, 10, encabezado, 1, 0, 'C')
        pdf.ln()

        # Agregar los datos
        for fila in datos:
            for elemento in fila:
                pdf.cell(40, 10, str(elemento), 1, 0, 'C')
            pdf.ln()

        # Guardar el PDF
        pdf.output(nombre_pdf)
        messagebox.showinfo("Informe", f"{titulo} generado exitosamente.")

# Funciones de Alta, Baja y Modificación de Pacientes
def alta_paciente(frame):
    limpiar_frame(frame)
    tk.Label(frame, text="Alta de Paciente", font=("Arial", 16)).grid(row=0, column=0, columnspan=2)

    tk.Label(frame, text="Apellido:").grid(row=1, column=0)
    apellido_entry = tk.Entry(frame)
    apellido_entry.grid(row=1, column=1)

    tk.Label(frame, text="Nombre:").grid(row=2, column=0)
    nombre_entry = tk.Entry(frame)
    nombre_entry.grid(row=2, column=1)

    tk.Label(frame, text="Obra Social:").grid(row=3, column=0)
    obra_social_entry = tk.Entry(frame)
    obra_social_entry.grid(row=3, column=1)

    tk.Label(frame, text="Número de Obra Social:").grid(row=4, column=0)
    numero_obra_social_entry = tk.Entry(frame)
    numero_obra_social_entry.grid(row=4, column=1)

    tk.Label(frame, text="Domicilio:").grid(row=5, column=0)
    domicilio_entry = tk.Entry(frame)
    domicilio_entry.grid(row=5, column=1)

    tk.Label(frame, text="Teléfono:").grid(row=6, column=0)
    telefono_entry = tk.Entry(frame)
    telefono_entry.grid(row=6, column=1)

    def guardar_paciente():
        apellido = apellido_entry.get()
        nombre = nombre_entry.get()
        obra_social = obra_social_entry.get()
        numero_obra_social = numero_obra_social_entry.get()
        domicilio = domicilio_entry.get()
        telefono = telefono_entry.get()

        conexion = conectar_bd()
        if conexion:
            cursor = conexion.cursor()
            cursor.execute("INSERT INTO PACIENTE (apellido, nombre, obra_social, numero_obra_social, domicilio, telefono) VALUES ( %s, %s, %s, %s, %s, %s)",
                           (apellido, nombre, obra_social, numero_obra_social, domicilio, telefono))
            conexion.commit()
            conexion.close()
            messagebox.showinfo("Alta de Paciente", "Paciente dado de alta exitosamente")
            limpiar_frame(frame)
        else:
            messagebox.showerror("Error", "No se pudo conectar con la base de datos")

    tk.Button(frame, text="Guardar", command=guardar_paciente).grid(row=8, column=0, columnspan=2)



def baja_paciente(frame):
    limpiar_frame(frame)
    tk.Label(frame, text="Baja de Paciente", font=("Arial", 16)).grid(row=0, column=0, columnspan=2)

    tk.Label(frame, text="Número de Obra Social:").grid(row=1, column=0)
    numero_obra_social_entry = tk.Entry(frame)
    numero_obra_social_entry.grid(row=1, column=1)

    def eliminar_paciente():
        numero_obra_social = numero_obra_social_entry.get()

        conexion = conectar_bd()
        if conexion:
            cursor = conexion.cursor()
            cursor.execute("DELETE FROM PACIENTE WHERE numero_obra_social = %s", (numero_obra_social,))
            conexion.commit()
            conexion.close()
            messagebox.showinfo("Éxito", "Paciente dado de baja exitosamente.")
        else:
            messagebox.showerror("Error", "No se pudo conectar a la base de datos.")

    tk.Button(frame, text="Eliminar", command=eliminar_paciente).grid(row=2, column=0, columnspan=2)



def modificar_paciente(frame):
    limpiar_frame(frame)
    tk.Label(frame, text="Modificar Paciente", font=("Arial", 16)).grid(row=0, column=0, columnspan=2)

    tk.Label(frame, text="Número de Obra Social:").grid(row=1, column=0)
    numero_obra_social_entry = tk.Entry(frame)
    numero_obra_social_entry.grid(row=1, column=1)

    tk.Label(frame, text="Nuevo Nombre:").grid(row=2, column=0)
    nuevo_nombre_entry = tk.Entry(frame)
    nuevo_nombre_entry.grid(row=2, column=1)

    tk.Label(frame, text="Nuevo Apellido:").grid(row=3, column=0)
    nuevo_apellido_entry = tk.Entry(frame)
    nuevo_apellido_entry.grid(row=3, column=1)

    tk.Label(frame, text="Nueva Dirección:").grid(row=4, column=0)
    nueva_direccion_entry = tk.Entry(frame)
    nueva_direccion_entry.grid(row=4, column=1)
    
    tk.Label(frame, text="Obra Social:").grid(row=5, column=0)
    obra_social_entry = tk.Entry(frame)
    obra_social_entry.grid(row=5, column=1)

    def actualizar_paciente():
        numero_obra_social = numero_obra_social_entry.get()
        nuevo_nombre = nuevo_nombre_entry.get()
        nuevo_apellido = nuevo_apellido_entry.get()
        nueva_direccion = nueva_direccion_entry.get()
        obra_social= obra_social_entry.get()
        conexion = conectar_bd()
        if conexion:
            cursor = conexion.cursor()
            cursor.execute("""
                UPDATE PACIENTE 
                SET nombre = %s, apellido = %s, domicilio = %s, obra_social = %s
                WHERE numero_obra_social = %s
            """, (nuevo_nombre, nuevo_apellido, nueva_direccion, obra_social, numero_obra_social))
            conexion.commit()
            conexion.close()
            messagebox.showinfo("Éxito", "Paciente modificado exitosamente.")
        else:
            messagebox.showerror("Error", "No se pudo conectar a la base de datos.")

    tk.Button(frame, text="Actualizar", command=actualizar_paciente).grid(row=6, column=0, columnspan=2)



# Funciones para Movimientos
def registrar_ingreso(frame):
    limpiar_frame(frame)
    tk.Label(frame, text="Registrar Ingreso", font=("Arial", 16)).grid(row=0, column=0, columnspan=2)

    tk.Label(frame, text="Número de Obra Social:").grid(row=1, column=0)
    numero_obra_social_entry = tk.Entry(frame)
    numero_obra_social_entry.grid(row=1, column=1)

    tk.Label(frame, text="Código del Médico:").grid(row=2, column=0)
    medico_entry = tk.Entry(frame)
    medico_entry.grid(row=2, column=1)

    tk.Label(frame, text="Fecha de Ingreso (YYYY-MM-DD):").grid(row=3, column=0)
    fecha_ingreso_entry = tk.Entry(frame)
    fecha_ingreso_entry.grid(row=3, column=1)

    tk.Label(frame, text="Habitación:").grid(row=4, column=0)
    habitacion_entry = tk.Entry(frame)
    habitacion_entry.grid(row=4, column=1)

    tk.Label(frame, text="Cama:").grid(row=5, column=0)
    cama_entry = tk.Entry(frame)
    cama_entry.grid(row=5, column=1)

    def guardar_ingreso():
        numero_obra_social = numero_obra_social_entry.get()
        codigo_medico = medico_entry.get()
        fecha_ingreso = fecha_ingreso_entry.get()
        habitacion = habitacion_entry.get()
        cama = cama_entry.get()

        conexion = conectar_bd()
        if conexion:
            cursor = conexion.cursor()
            cursor.execute("""
                INSERT INTO MOVIMIENTOS (codigo_paciente, codigo_medico, fecha_ingreso, habitacion, cama) 
                VALUES ((SELECT codigo FROM PACIENTE WHERE numero_obra_social = %s), %s, %s, %s, %s)
            """, (numero_obra_social, codigo_medico, fecha_ingreso, habitacion, cama))
            conexion.commit()
            conexion.close()
            messagebox.showinfo("Éxito", "Ingreso registrado exitosamente.")
        else:
            messagebox.showerror("Error", "No se pudo conectar a la base de datos.")

    tk.Button(frame, text="Registrar", command=guardar_ingreso).grid(row=6, column=0, columnspan=2)



def registrar_alta(frame):
    limpiar_frame(frame)
    tk.Label(frame, text="Registrar Alta", font=("Arial", 16)).grid(row=0, column=0, columnspan=2)

    tk.Label(frame, text="Número de Obra Social:").grid(row=1, column=0)
    numero_obra_social_entry = tk.Entry(frame)
    numero_obra_social_entry.grid(row=1, column=1)

    tk.Label(frame, text="Fecha de Alta (YYYY-MM-DD):").grid(row=2, column=0)
    fecha_alta_entry = tk.Entry(frame)
    fecha_alta_entry.grid(row=2, column=1)

    def guardar_alta():
        numero_obra_social = numero_obra_social_entry.get()
        fecha_alta = fecha_alta_entry.get()

        conexion = conectar_bd()
        if conexion:
            cursor = conexion.cursor()
            cursor.execute("""
                UPDATE MOVIMIENTOS 
                SET fecha_alta = %s 
                WHERE codigo_paciente = (SELECT codigo FROM PACIENTE WHERE numero_obra_social = %s) 
                AND fecha_alta IS NULL
            """, (fecha_alta, numero_obra_social))
            conexion.commit()
            conexion.close()
            messagebox.showinfo("Éxito", "Alta registrada exitosamente.")
        else:
            messagebox.showerror("Error", "No se pudo conectar a la base de datos.")

    tk.Button(frame, text="Registrar", command=guardar_alta).grid(row=3, column=0, columnspan=2)


# Limpiar el frame antes de cargar una nueva vista
def limpiar_frame(frame):
    for widget in frame.winfo_children():
        widget.destroy()

# Configuración de la interfaz gráfica
ventana = tk.Tk()
ventana.title("Sistema Hospitalario")
ventana.geometry("800x640")
ventana.resizable(False, False)

frame = tk.Frame(ventana)
frame.pack(expand=True, fill="both")

# Menú principal
menu_principal = tk.Menu(ventana)
ventana.config(menu=menu_principal)

# Menú ABM (Altas, Bajas, Modificaciones)
menu_abm = tk.Menu(menu_principal, tearoff=0)
menu_principal.add_cascade(label="ABM", menu=menu_abm)
menu_abm.add_command(label="Alta Paciente", command=lambda: alta_paciente(frame))
menu_abm.add_command(label="Baja Paciente", command=lambda: baja_paciente(frame))
menu_abm.add_command(label="Modificar Paciente", command=lambda: modificar_paciente(frame))

# Menú Movimientos
menu_movimientos = tk.Menu(menu_principal, tearoff=0)
menu_principal.add_cascade(label="Movimientos", menu=menu_movimientos)
menu_movimientos.add_command(label="Registrar Ingreso", command=lambda: registrar_ingreso(frame))
menu_movimientos.add_command(label="Registrar Alta", command=lambda: registrar_alta(frame))

# Menú Informes
menu_informes = tk.Menu(menu_principal, tearoff=0)
menu_principal.add_cascade(label="Informes", menu=menu_informes)
menu_informes.add_command(label="Camas Ocupadas", command=lambda: generar_informe("camas_ocupadas"))
menu_informes.add_command(label="Pacientes por Médico", command=lambda: generar_informe("pacientes_por_medico"))
menu_informes.add_command(label="Pacientes Ingresados entre Fechas", command=lambda: generar_informe("pacientes_ingresados_fechas"))
menu_informes.add_command(label="Pacientes con Alta entre Fechas", command=lambda: generar_informe("pacientes_alta_fechas"))
menu_informes.add_command(label="Pacientes con Múltiples Ingresos", command=lambda: generar_informe("pacientes_multiples_ingresos"))

# Submenú dentro del menú "Informes" para los Médicos del Nosocomio
submenu_medicos = tk.Menu(menu_informes, tearoff=0)
menu_informes.add_cascade(label="Médicos del Nosocomio", menu=submenu_medicos)
submenu_medicos.add_command(label="Ordenar por Código", command=lambda: generar_informe("medicos_por_codigo"))
submenu_medicos.add_command(label="Ordenar por Apellido y Nombre", command=lambda: generar_informe("medicos_por_apellido_nombre"))
submenu_medicos.add_command(label="Ordenar por Especialidad", command=lambda: generar_informe("medicos_por_especialidad"))

# Opción de salir
menu_principal.add_command(label="Salir", command=ventana.quit)

ventana.mainloop()
