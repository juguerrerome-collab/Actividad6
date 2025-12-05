import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
from datetime import datetime


class Contacto:
    # Clase simple para guardar los datos de un contacto
    def __init__(self, nombres, apellidos, fecha, direccion, telefono, correo):
        self.nombres = nombres
        self.apellidos = apellidos
        self.fecha = fecha
        self.direccion = direccion
        self.telefono = telefono
        self.correo = correo

    def __str__(self):
        # Lo que se muestra en la lista
        return f"{self.nombres} - {self.apellidos} - {self.fecha}"


class ListaContactos:
    def __init__(self):
        self.lista = []

    def agregar(self, contacto):
        self.lista.append(contacto)


class VentanaContactos:
    def __init__(self, root):
        self.root = root
        self.root.title("Agenda de Contactos")

        self.lista_contactos = ListaContactos()

        # --- Entradas y etiquetas ---
        tk.Label(root, text="Nombres:").grid(row=0, column=0)
        tk.Label(root, text="Apellidos:").grid(row=1, column=0)
        tk.Label(root, text="Fecha nacimiento (YYYY-MM-DD):").grid(row=2, column=0)
        tk.Label(root, text="Dirección:").grid(row=3, column=0)
        tk.Label(root, text="Teléfono:").grid(row=4, column=0)
        tk.Label(root, text="Correo:").grid(row=5, column=0)

        self.c_nombres = tk.Entry(root)
        self.c_apellidos = tk.Entry(root)
        self.c_fecha = tk.Entry(root)
        self.c_direccion = tk.Entry(root)
        self.c_telefono = tk.Entry(root)
        self.c_correo = tk.Entry(root)

        self.c_nombres.grid(row=0, column=1)
        self.c_apellidos.grid(row=1, column=1)
        self.c_fecha.grid(row=2, column=1)
        self.c_direccion.grid(row=3, column=1)
        self.c_telefono.grid(row=4, column=1)
        self.c_correo.grid(row=5, column=1)

        # --- Lista gráfica ---
        self.lista_grafica = tk.Listbox(root, width=45, height=10)
        self.lista_grafica.grid(row=0, column=3, rowspan=7, padx=10)

        # --- Botón agregar ---
        self.boton_agregar = tk.Button(root, text="Agregar contacto", command=self.agregar_contacto)
        self.boton_agregar.grid(row=6, column=1, pady=10)

    def agregar_contacto(self):
        a = self.c_nombres.get().strip()
        b = self.c_apellidos.get().strip()
        c = self.c_fecha.get().strip()
        d = self.c_direccion.get().strip()
        e = self.c_telefono.get().strip()
        f = self.c_correo.get().strip()

        # Validación sencilla (estilo estudiante)
        if a == "" or b == "" or c == "" or d == "" or e == "" or f == "":
            messagebox.showwarning("Error", "No se permiten campos vacíos.")
            return

        # Validar formato de fecha (básico)
        try:
            datetime.strptime(c, "%Y-%m-%d")
        except:
            messagebox.showerror("Fecha incorrecta", "Formato de fecha inválido (use YYYY-MM-DD)")
            return

        contacto = Contacto(a, b, c, d, e, f)
        self.lista_contactos.agregar(contacto)

        self.lista_grafica.insert(tk.END, str(contacto))

        # Limpiar entradas
        self.c_nombres.delete(0, tk.END)
        self.c_apellidos.delete(0, tk.END)
        self.c_fecha.delete(0, tk.END)
        self.c_direccion.delete(0, tk.END)
        self.c_telefono.delete(0, tk.END)
        self.c_correo.delete(0, tk.END)


# --- Programa principal ---
if __name__ == "__main__":
    root = tk.Tk()
    app = VentanaContactos(root)
    root.mainloop()
