import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime, date

# Este formato lo usaré para no confundirme con las fechas
FORMATO_FECHA = "%Y-%m-%d"

# ---------------------- MODELOS BÁSICOS -----------------------

class Huesped:
    def __init__(self, nombre, apellido, documento, fecha_ingreso):
        self.nombre = nombre
        self.apellido = apellido
        self.documento = documento
        self.fecha_ingreso = fecha_ingreso
        self.fecha_salida = None

    def dias(self):
        if self.fecha_salida is None:
            return 0
        return (self.fecha_salida - self.fecha_ingreso).days


class Habitacion:
    def __init__(self, numero, tipo, precio):
        self.numero = numero
        self.tipo = tipo
        self.precio = precio
        self.huespedes = []      # lista de Huesped
        self.disponible = True
        self.historial = []      # para guardar huéspedes cuando salen


class Hotel:
    def __init__(self):
        self.habitaciones = []
        
        # Creo 10 habitaciones con tipos variados (como ejemplo)
        # 1-4: simples
        # 5-7: dobles
        # 8-10: triples
        for n in range(1, 11):
            if n <= 4:
                tipo = "Simple"
                precio = 120000
            elif n <= 7:
                tipo = "Doble"
                precio = 180000
            else:
                tipo = "Triple"
                precio = 250000

            self.habitaciones.append(Habitacion(n, tipo, precio))

    def buscar(self, num):
        for h in self.habitaciones:
            if h.numero == num:
                return h
        return None

    def esta_ocupada(self, num):
        hab = self.buscar(num)
        return hab is not None and not hab.disponible

# ---------------------- VENTANA PRINCIPAL -----------------------

class VentanaPrincipal(tk.Tk):
    def __init__(self, hotel):
        super().__init__()
        self.hotel = hotel
        self.title("Hotel UNAL")
        self.geometry("320x200")

        self.crear_menu()

        tk.Label(self, text="Menú → Consultar o Registrar salida").pack(expand=True)

    def crear_menu(self):
        menu = tk.Menu(self)
        opciones = tk.Menu(menu, tearoff=0)

        opciones.add_command(label="Consultar habitaciones", command=self.abrir_consultar)
        opciones.add_command(label="Registrar salida", command=self.solicitar_salida)
        opciones.add_command(label="Historial habitación", command=self.historial_hab)
        opciones.add_command(label="Historial por huésped", command=self.historial_doc)

        menu.add_cascade(label="Opciones", menu=opciones)
        self.config(menu=menu)

    def abrir_consultar(self):
        VentanaHabitaciones(self, self.hotel)

    def solicitar_salida(self):
        num = simpledialog.askinteger("Salida", "Número de habitación (1-10):", minvalue=1, maxvalue=10)
        if num is None:
            return
        if not self.hotel.esta_ocupada(num):
            messagebox.showinfo("Info", "La habitación no está ocupada.")
            return
        VentanaSalida(self, self.hotel, num)

    def historial_hab(self):
        num = simpledialog.askinteger("Historial", "Número de habitación (1-10):", minvalue=1, maxvalue=10)
        if num is None:
            return

        hab = self.hotel.buscar(num)
        if hab is None:
            messagebox.showerror("Error", "Habitación no existe.")
            return

        texto = ""
        if len(hab.historial) == 0:
            texto = "Sin historial registrado."
        else:
            for h in hab.historial:
                texto += f"{h.nombre} {h.apellido} - {h.documento}\n"
                texto += f"Ingreso: {h.fecha_ingreso} / Salida: {h.fecha_salida}\n\n"

        messagebox.showinfo(f"Historial Hab {num}", texto)

    def historial_doc(self):
        doc = simpledialog.askinteger("Historial por Documento", "Documento del huésped:")
        if doc is None:
            return

        texto = ""
        for hab in self.hotel.habitaciones:
            for h in hab.historial:
                if h.documento == doc:
                    texto += f"Habitación {hab.numero}\n"
                    texto += f"Ingreso: {h.fecha_ingreso} - Salida: {h.fecha_salida}\n\n"

        if texto == "":
            texto = "No se encontró registro."

        messagebox.showinfo("Historial huésped", texto)

# ---------------------- CONSULTA Y RESERVA -----------------------

class VentanaHabitaciones(tk.Toplevel):
    def __init__(self, parent, hotel):
        super().__init__(parent)
        self.hotel = hotel
        self.title("Habitaciones")
        self.geometry("700x260")

        self.labels = {}
        self.iniciar()

    def iniciar(self):
        frame = ttk.Frame(self, padding=10)
        frame.pack(fill="both", expand=True)

        for i, hab in enumerate(self.hotel.habitaciones):
            col = i % 5
            row = (i // 5) * 3

            ttk.Label(frame, text=f"Hab {hab.numero} ({hab.tipo})").grid(row=row, column=col)
            lbl_estado = ttk.Label(frame, text=("Libre" if hab.disponible else "Ocupada"))
            lbl_estado.grid(row=row+1, column=col)
            self.labels[hab.numero] = lbl_estado

        # selector
        control = ttk.Frame(frame)
        control.grid(row=6, column=0, columnspan=5, pady=15)

        ttk.Label(control, text="Reservar habitación: ").grid(row=0, column=0)
        self.spin = tk.Spinbox(control, from_=1, to=10, width=5)
        self.spin.grid(row=0, column=1)

        ttk.Button(control, text="Aceptar", command=self.aceptar).grid(row=0, column=2, padx=10)
        ttk.Button(control, text="Actualizar", command=self.actualizar).grid(row=0, column=3)

    def aceptar(self):
        try:
            num = int(self.spin.get())
        except:
            messagebox.showerror("Error", "Número inválido.")
            return

        hab = self.hotel.buscar(num)
        if hab is None:
            messagebox.showerror("Error", "Hab no existe.")
            return

        if not hab.disponible:
            messagebox.showinfo("Info", "Habitación ocupada.")
            return

        VentanaIngreso(self, self.hotel, num)
        self.withdraw()

    def actualizar(self):
        for hab in self.hotel.habitaciones:
            self.labels[hab.numero].config(text=("Libre" if hab.disponible else "Ocupada"))
        if not self.winfo_viewable():
            self.deiconify()

# ---------------------- INGRESO -----------------------

class VentanaIngreso(tk.Toplevel):
    def __init__(self, parent, hotel, num):
        super().__init__(parent)
        self.hotel = hotel
        self.num = num
        self.parent = parent
        self.title("Ingreso")
        self.geometry("350x250")
        self.iniciar()

    def iniciar(self):
        f = ttk.Frame(self, padding=10)
        f.pack(fill="both", expand=True)

        ttk.Label(f, text=f"Habitación {self.num}").grid(row=0, column=0, columnspan=2)

        ttk.Label(f, text="Fecha ingreso (yyyy-mm-dd):").grid(row=1, column=0)
        self.e_fecha = ttk.Entry(f)
        self.e_fecha.grid(row=1, column=1)

        ttk.Label(f, text="Nombre:").grid(row=2, column=0)
        self.e_nom = ttk.Entry(f)
        self.e_nom.grid(row=2, column=1)

        ttk.Label(f, text="Apellido:").grid(row=3, column=0)
        self.e_ape = ttk.Entry(f)
        self.e_ape.grid(row=3, column=1)

        ttk.Label(f, text="Documento:").grid(row=4, column=0)
        self.e_doc = ttk.Entry(f)
        self.e_doc.grid(row=4, column=1)

        ttk.Button(f, text="Registrar", command=self.registrar).grid(row=5, column=0, pady=10)
        ttk.Button(f, text="Cancelar", command=self.cancelar).grid(row=5, column=1)

    def registrar(self):
        nom = self.e_nom.get().strip()
        ape = self.e_ape.get().strip()
        doc = self.e_doc.get().strip()
        fecha_txt = self.e_fecha.get().strip()

        if not nom or not ape or not doc or not fecha_txt:
            messagebox.showerror("Error", "Todos los campos son obligatorios.")
            return

        try:
            documento = int(doc)
        except:
            messagebox.showerror("Error", "Documento inválido.")
            return

        try:
            fecha = datetime.strptime(fecha_txt, FORMATO_FECHA).date()
        except:
            messagebox.showerror("Error", "Formato de fecha incorrecto.")
            return

        hab = self.hotel.buscar(self.num)
        if hab is None:
            messagebox.showerror("Error", "Habitación no existe.")
            return

        # Registramos 1 huésped (si fuera doble o triple se puede agregar más adelante si quieres)
        huesp = Huesped(nom, ape, documento, fecha)
        hab.huespedes.append(huesp)
        hab.disponible = False

        messagebox.showinfo("OK", "Huésped registrado.")
        self.destroy()
        self.parent.deiconify()

    def cancelar(self):
        self.parent.deiconify()
        self.destroy()

# ---------------------- SALIDA -----------------------

class VentanaSalida(tk.Toplevel):
    def __init__(self, parent, hotel, num):
        super().__init__(parent)
        self.hotel = hotel
        self.num = num
        self.hab = self.hotel.buscar(num)
        self.title("Salida")
        self.geometry("350x260")
        self.iniciar()

    def iniciar(self):
        f = ttk.Frame(self, padding=10)
        f.pack()

        fecha_ingreso = ""
        if self.hab.huespedes:
            fecha_ingreso = self.hab.huespedes[0].fecha_ingreso.strftime(FORMATO_FECHA)

        ttk.Label(f, text=f"Habitación {self.num}").grid(row=0, column=0, columnspan=2)
        ttk.Label(f, text=f"Fecha ingreso: {fecha_ingreso}").grid(row=1, column=0, columnspan=2)

        ttk.Label(f, text="Fecha salida (yyyy-mm-dd):").grid(row=2, column=0)
        self.e_salida = ttk.Entry(f)
        self.e_salida.grid(row=2, column=1)

        ttk.Label(f, text="Días:").grid(row=3, column=0)
        self.lbl_dias = ttk.Label(f, text="0")
        self.lbl_dias.grid(row=3, column=1)

        ttk.Label(f, text="Total:").grid(row=4, column=0)
        self.lbl_total = ttk.Label(f, text="$0")
        self.lbl_total.grid(row=4, column=1)

        ttk.Button(f, text="Calcular", command=self.calcular).grid(row=5, column=0, pady=10)
        self.btn_salir = ttk.Button(f, text="Registrar salida", command=self.registrar_salida, state="disabled")
        self.btn_salir.grid(row=5, column=1)

    def calcular(self):
        fecha_txt = self.e_salida.get().strip()
        if not fecha_txt:
            messagebox.showerror("Error", "Ingrese fecha salida.")
            return

        try:
            fecha_salida = datetime.strptime(fecha_txt, FORMATO_FECHA).date()
        except:
            messagebox.showerror("Error", "Formato incorrecto.")
            return

        huesp = self.hab.huespedes[0]
        if fecha_salida <= huesp.fecha_ingreso:
            messagebox.showerror("Error", "Debe ser mayor a la fecha de ingreso.")
            return

        dias = (fecha_salida - huesp.fecha_ingreso).days
        total = dias * self.hab.precio

        huesp.fecha_salida = fecha_salida

        self.lbl_dias.config(text=str(dias))
        self.lbl_total.config(text=f"${total:,}")
        self.btn_salir.config(state="normal")

    def registrar_salida(self):
        # Mover al historial
        for h in self.hab.huespedes:
            self.hab.historial.append(h)

        # Liberar hab
        self.hab.huespedes = []
        self.hab.disponible = True

        messagebox.showinfo("OK", "Salida registrada.")
        self.destroy()

# ---------------------- MAIN -----------------------

def main():
    hotel = Hotel()
    VentanaPrincipal(hotel).mainloop()

if __name__ == "__main__":
    main()
