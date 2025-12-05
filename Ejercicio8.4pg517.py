import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pickle

# =========================================
# CLASE EMPLEADO
# =========================================
class Empleado:
    def __init__(self, nombre, apellidos, cargo, genero,
                 salario_dia, dias, otros, salud, pension):

        self.nombre = nombre
        self.apellidos = apellidos
        self.cargo = cargo
        self.genero = genero
        self.salario_dia = salario_dia
        self.dias = dias
        self.otros = otros
        self.salud = salud
        self.pension = pension

    def calcular_nomina(self):
        return (self.salario_dia * self.dias) + self.otros - self.salud - self.pension


# =========================================
# CLASE LISTA EMPLEADOS
# =========================================
class ListaEmpleados:
    def __init__(self):
        self.lista = []

    def agregar(self, empleado):
        self.lista.append(empleado)

    def editar(self, indice, empleado):
        self.lista[indice] = empleado

    def eliminar(self, indice):
        self.lista.pop(indice)

    def matriz(self):
        return [
            [e.nombre, e.apellidos, f"{e.calcular_nomina():.2f}"]
            for e in self.lista
        ]

    def total(self):
        return sum(e.calcular_nomina() for e in self.lista)

    def convertir_texto(self):
        texto = ""
        for e in self.lista:
            texto += (
                f"Nombre = {e.nombre}\n"
                f"Apellidos = {e.apellidos}\n"
                f"Cargo = {e.cargo}\n"
                f"Género = {e.genero}\n"
                f"Salario día = {e.salario_dia}\n"
                f"Días trabajados = {e.dias}\n"
                f"Otros ingresos = {e.otros}\n"
                f"Salud = {e.salud}\n"
                f"Pensiones = {e.pension}\n"
                "------------------------\n"
            )
        texto += f"Total Nómina = {self.total():.2f}"
        return texto


# =========================================
# VENTANA PARA AGREGAR / EDITAR EMPLEADO
# =========================================
class VentanaEmpleado(tk.Toplevel):
    def __init__(self, master, lista, indice=None):
        super().__init__(master)
        self.lista = lista
        self.indice = indice
        self.title("Empleado")
        self.geometry("330x400")

        tk.Label(self, text="Nombre:").place(x=20, y=20)
        self.nombre = tk.Entry(self)
        self.nombre.place(x=150, y=20)

        tk.Label(self, text="Apellidos:").place(x=20, y=60)
        self.apellidos = tk.Entry(self)
        self.apellidos.place(x=150, y=60)

        tk.Label(self, text="Cargo:").place(x=20, y=100)
        self.cargo = ttk.Combobox(self, values=["Directivo", "Estratégico", "Operativo"])
        self.cargo.place(x=150, y=100)
        self.cargo.current(0)

        tk.Label(self, text="Género:").place(x=20, y=140)
        self.genero = tk.StringVar(value="Masculino")
        tk.Radiobutton(self, text="Masculino", variable=self.genero, value="Masculino").place(x=150, y=140)
        tk.Radiobutton(self, text="Femenino", variable=self.genero, value="Femenino").place(x=150, y=170)

        tk.Label(self, text="Salario día:").place(x=20, y=210)
        self.salario = tk.Entry(self)
        self.salario.place(x=150, y=210)

        tk.Label(self, text="Días trabajados:").place(x=20, y=250)
        self.dias = tk.Spinbox(self, from_=1, to=31)
        self.dias.place(x=150, y=250)

        tk.Label(self, text="Otros ingresos:").place(x=20, y=290)
        self.otros = tk.Entry(self)
        self.otros.place(x=150, y=290)

        tk.Label(self, text="Salud:").place(x=20, y=320)
        self.salud = tk.Entry(self)
        self.salud.place(x=150, y=320)

        tk.Label(self, text="Pensiones:").place(x=20, y=350)
        self.pension = tk.Entry(self)
        self.pension.place(x=150, y=350)

        tk.Button(self, text="Guardar", command=self.guardar).place(x=60, y=370)
        tk.Button(self, text="Borrar campos", command=self.limpiar).place(x=160, y=370)

        # Si viene para editar, precargar datos
        if self.indice is not None:
            self.cargar_datos()

    def limpiar(self):
        self.nombre.delete(0, tk.END)
        self.apellidos.delete(0, tk.END)
        self.salario.delete(0, tk.END)
        self.otros.delete(0, tk.END)
        self.salud.delete(0, tk.END)
        self.pension.delete(0, tk.END)

    def cargar_datos(self):
        emp = self.lista.lista[self.indice]

        self.nombre.insert(0, emp.nombre)
        self.apellidos.insert(0, emp.apellidos)
        self.cargo.set(emp.cargo)
        self.genero.set(emp.genero)
        self.salario.insert(0, emp.salario_dia)
        self.dias.delete(0, tk.END)
        self.dias.insert(0, emp.dias)
        self.otros.insert(0, emp.otros)
        self.salud.insert(0, emp.salud)
        self.pension.insert(0, emp.pension)

    def guardar(self):
        try:
            emp = Empleado(
                self.nombre.get(),
                self.apellidos.get(),
                self.cargo.get(),
                self.genero.get(),
                float(self.salario.get()),
                int(self.dias.get()),
                float(self.otros.get()),
                float(self.salud.get()),
                float(self.pension.get())
            )

            if self.indice is None:
                self.lista.agregar(emp)
            else:
                self.lista.editar(self.indice, emp)

            messagebox.showinfo("Correcto", "Datos guardados")
            self.destroy()

        except:
            messagebox.showerror("Error", "Datos inválidos")


# =========================================
# VENTANA NÓMINA (EDITAR / ELIMINAR)
# =========================================
class VentanaNomina(tk.Toplevel):
    def __init__(self, master, lista):
        super().__init__(master)
        self.lista = lista
        self.title("Nómina")
        self.geometry("420x350")

        columnas = ("nombre", "apellidos", "sueldo")
        self.tabla = ttk.Treeview(self, columns=columnas, show="headings")
        self.tabla.heading("nombre", text="Nombre")
        self.tabla.heading("apellidos", text="Apellidos")
        self.tabla.heading("sueldo", text="Sueldo")

        self.tabla.pack(pady=10)

        self.cargar_tabla()

        tk.Button(self, text="Editar", command=self.editar).pack()
        tk.Button(self, text="Eliminar", command=self.eliminar).pack()

        tk.Label(self, text=f"Total = {self.lista.total():.2f}").pack()

    def cargar_tabla(self):
        for i in self.tabla.get_children():
            self.tabla.delete(i)

        for fila in self.lista.matriz():
            self.tabla.insert("", tk.END, values=fila)

    def obtener_indice(self):
        seleccionado = self.tabla.focus()
        if not seleccionado:
            messagebox.showwarning("Atención", "Seleccione un empleado")
            return None
        return self.tabla.index(seleccionado)

    def editar(self):
        indice = self.obtener_indice()
        if indice is not None:
            VentanaEmpleado(self, self.lista, indice=indice)
            self.wait_window()
            self.cargar_tabla()

    def eliminar(self):
        indice = self.obtener_indice()
        if indice is not None:
            self.lista.eliminar(indice)
            self.cargar_tabla()


# =========================================
# VENTANA PRINCIPAL
# =========================================
class VentanaPrincipal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Nómina")
        self.geometry("250x200")

        self.empleados = ListaEmpleados()

        barra = tk.Menu(self)
        menu = tk.Menu(barra, tearoff=0)
        menu.add_command(label="Agregar empleado", command=self.abrir_agregar)
        menu.add_command(label="Calcular nómina", command=self.abrir_nomina)
        menu.add_separator()
        menu.add_command(label="Guardar archivo binario", command=self.guardar_binario)
        menu.add_command(label="Cargar archivo binario", command=self.cargar_binario)

        barra.add_cascade(label="Menú", menu=menu)
        self.config(menu=barra)

    def abrir_agregar(self):
        VentanaEmpleado(self, self.empleados)

    def abrir_nomina(self):
        VentanaNomina(self, self.empleados)

    def guardar_binario(self):
        archivo = filedialog.asksaveasfilename(defaultextension=".bin")
        if archivo:
            with open(archivo, "wb") as f:
                pickle.dump(self.empleados.lista, f)
            messagebox.showinfo("Correcto", "Archivo guardado")

    def cargar_binario(self):
        archivo = filedialog.askopenfilename()
        if archivo:
            with open(archivo, "rb") as f:
                self.empleados.lista = pickle.load(f)
            messagebox.showinfo("Correcto", "Datos cargados")


# =========================================
# INICIO
# =========================================
if __name__ == "__main__":
    VentanaPrincipal().mainloop()
