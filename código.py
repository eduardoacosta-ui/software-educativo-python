import json
import os
import shutil
import datetime
import customtkinter as ctk
from tkinter import messagebox, filedialog
import mysql.connector
from google import genai

# Configuración inicial del tema visual
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


def obtener_conexion():
    """Establece la conexión con la base de datos MySQL"""
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="sistema_ofimática"
        )
    except Exception as e:
        print(f"Error de conexión a la Base de Datos: {e}")
        return None


def registrar_auditoria(usuario_afectado, accion):
    """Registra un evento de auditoría en tiempo real en la base de datos"""
    conexion = obtener_conexion()
    if conexion:
        try:
            cursor = conexion.cursor()
            sql = "INSERT INTO auditoria (usuario_afectado, accion) VALUES (%s, %s)"
            cursor.execute(sql, (usuario_afectado, accion))
            conexion.commit()
            cursor.close()
            conexion.close()
        except Exception as e:
            print(f"Error al registrar auditoría: {e}")


class SoftwareOfimaticaApp(ctk.CTk):

    def toggle_fullscreen(self, event=None):
        """Alterna entre pantalla completa y modo ventana normal"""
        estado_actual = bool(self.attributes("-fullscreen"))
        self.attributes("-fullscreen", not estado_actual)

    def salir_fullscreen(self, event=None):
        """Sale de pantalla completa al presionar Escape"""
        self.attributes("-fullscreen", False)

    def abrir_creador_clase_ia(self):
        """Ventana para que el admin cree y publique clases de forma manual con texto e imágenes"""
        ventana_manual = ctk.CTkToplevel(self)
        ventana_manual.title("Creador Manual de Clases y Tutoriales")
        ventana_manual.geometry("650x700")
        ventana_manual.resizable(False, False)
        ventana_manual.grab_set()

        # Variable para almacenar la ruta de la imagen seleccionada
        self.ruta_imagen_seleccionada = None

        frame_bg = ctk.CTkFrame(ventana_manual, fg_color="#12121C")
        frame_bg.pack(fill="both", expand=True, padx=15, pady=15)

        ctk.CTkLabel(frame_bg, text="📝 Creador y Publicador de Clases Manuales", font=("Segoe UI", 18, "bold"), text_color="#3B82F6").pack(pady=(15, 5))
        ctk.CTkLabel(frame_bg, text="Redacta el contenido paso a paso y añade capturas o imágenes explicativas.", font=("Segoe UI", 12), text_color="#A0A0B0").pack(pady=(0, 15))

        # Campos de entrada
        frame_inputs = ctk.CTkFrame(frame_bg, fg_color="transparent")
        frame_inputs.pack(fill="x", padx=20, pady=5)

        ctk.CTkLabel(frame_inputs, text="Título de la Clase:", font=("Segoe UI", 12, "bold"), text_color="#E5E7EB").pack(anchor="w", pady=(0, 2))
        entry_titulo = ctk.CTkEntry(frame_inputs, placeholder_text="Ej: Tutorial paso a paso de Tablas en Word", width=570, height=38, fg_color="#1E1E2E")
        entry_titulo.pack(anchor="w", pady=(0, 10))

        ctk.CTkLabel(frame_inputs, text="Módulo o Tema:", font=("Segoe UI", 12, "bold"), text_color="#E5E7EB").pack(anchor="w", pady=(0, 2))
        entry_tema = ctk.CTkEntry(frame_inputs, placeholder_text="Ej: Word / Excel / PowerPoint", width=570, height=38, fg_color="#1E1E2E")
        entry_tema.pack(anchor="w", pady=(0, 10))

        ctk.CTkLabel(frame_inputs, text="Contenido y Explicación:", font=("Segoe UI", 12, "bold"), text_color="#E5E7EB").pack(anchor="w", pady=(0, 2))
        texto_contenido = ctk.CTkTextbox(frame_inputs, width=570, height=200, fg_color="#1E1E2E", font=("Segoe UI", 12))
        texto_contenido.pack(anchor="w", pady=(0, 10))

        # Sección para adjuntar imagen / captura de pantalla
        frame_imagen = ctk.CTkFrame(frame_bg, fg_color="#1E1E2E", corner_radius=8)
        frame_imagen.pack(fill="x", padx=20, pady=10)

        lbl_estado_img = ctk.CTkLabel(frame_imagen, text="📷 Ninguna imagen seleccionada", font=("Segoe UI", 11), text_color="#9CA3AF")
        lbl_estado_img.pack(side="left", padx=15, pady=12)

        def seleccionar_imagen():
            archivo = filedialog.askopenfilename(
                title="Seleccionar Captura o Imagen",
                filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.webp")]
            )
            if archivo:
                self.ruta_imagen_seleccionada = archivo
                nombre_corto = archivo.split("/")[-1].split("\\")[-1]
                lbl_estado_img.configure(text=f"🖼️ Imagen: {nombre_corto}", text_color="#10B981")

        btn_cargar_img = ctk.CTkButton(
            frame_imagen, text="📁 Subir Foto / Captura", font=("Segoe UI", 11, "bold"),
            fg_color="#4B5563", hover_color="#374151", width=150, height=32,
            command=seleccionar_imagen
        )
        btn_cargar_img.pack(side="right", padx=15, pady=10)

        def publicar_clase_manual():
            titulo = entry_titulo.get().strip()
            tema = entry_tema.get().strip()
            contenido = texto_contenido.get("1.0", "end").strip()

            if not titulo or not tema or not contenido:
                messagebox.showwarning("Campos Incompletos", "Por favor completa el título, el tema y el contenido.")
                return

            conexion = obtener_conexion()
            if conexion:
                try:
                    cursor = conexion.cursor()
                    sql = "INSERT INTO clases (titulo, tema, contenido_interactivo, creado_por) VALUES (%s, %s, %s, %s)"

                    contenido_final = contenido
                    if self.ruta_imagen_seleccionada:
                        contenido_final += f"\n\n[Imagen adjunta: {self.ruta_imagen_seleccionada}]"

                    cursor.execute(sql, (titulo, tema, contenido_final, self.usuario_actual['nombre']))
                    conexion.commit()
                    cursor.close()
                    conexion.close()

                    registrar_auditoria(self.usuario_actual['nombre'], f"Publicó clase manual: {titulo}")
                    messagebox.showinfo("¡Éxito!", "📚 ¡La clase manual ha sido publicada con éxito!")
                    ventana_manual.destroy()
                except Exception as e:
                    messagebox.showerror("Error de Base de Datos", f"No se pudo guardar la clase: {e}")

        # Botón final de publicación
        ctk.CTkButton(
            frame_bg, text="🚀 Publicar Clase Oficial", font=("Segoe UI", 14, "bold"),
            fg_color="#10B981", hover_color="#059669", width=250, height=45,
            command=publicar_clase_manual
        ).pack(pady=15)

    def _obtener_carpeta_videos(self):
        import os, sys
        if getattr(sys, "frozen", False):
            base_dir = os.path.dirname(sys.executable)
        else:
            base_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
        carpeta_videos = os.path.join(base_dir, "videos_ofimatica")
        for cat in ("Word", "Excel", "PowerPoint"):
            os.makedirs(os.path.join(carpeta_videos, cat), exist_ok=True)
        return carpeta_videos

    def _cargar_catalogo_videos(self, categoria=None):
        conexion = obtener_conexion()
        if not conexion:
            return []
        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            if categoria and categoria != "Todos":
                sql = """
                    SELECT id, titulo, categoria, archivo, creado_por, usuario_id, fecha_hora
                    FROM videos_clases
                    WHERE categoria = %s
                    ORDER BY id DESC
                """
                cursor.execute(sql, (categoria,))
            else:
                sql = """
                    SELECT id, titulo, categoria, archivo, creado_por, usuario_id, fecha_hora
                    FROM videos_clases
                    ORDER BY id DESC
                """
                cursor.execute(sql)
            return cursor.fetchall()
        except Exception as e:
            print(f"Error al consultar videos_clases: {e}")
            return []
        finally:
            if cursor:
                cursor.close()
            conexion.close()

    def abrir_gestionar_videos_admin(self):
        """Permite al Administrador (o SU) subir y quitar videos en Word, Excel y PowerPoint"""
        carpeta_videos = self._obtener_carpeta_videos()
        ruta_video_origen = {"valor": None}

        ventana_vid = ctk.CTkToplevel(self)
        ventana_vid.title("Gestión de Videos de Clases y Lecciones")
        ventana_vid.geometry("720x680")
        ventana_vid.resizable(False, False)
        ventana_vid.grab_set()

        frame_bg = ctk.CTkFrame(ventana_vid, fg_color="#12121C")
        frame_bg.pack(fill="both", expand=True, padx=15, pady=15)

        ctk.CTkLabel(
            frame_bg,
            text="🎬 Gestión de Videos (Word, Excel y PowerPoint)",
            font=("Segoe UI", 17, "bold"),
            text_color="#60A5FA"
        ).pack(pady=(12, 8))

        card_subir = ctk.CTkFrame(frame_bg, fg_color="#1E1E2E", corner_radius=12)
        card_subir.pack(fill="x", padx=15, pady=(0, 12))

        fila_1 = ctk.CTkFrame(card_subir, fg_color="transparent")
        fila_1.pack(fill="x", padx=15, pady=(12, 6))

        entry_titulo_vid = ctk.CTkEntry(
            fila_1,
            placeholder_text="Título del video o lección (ej. Tablas dinámicas en Excel)",
            width=430,
            height=35,
            fg_color="#12121C"
        )
        entry_titulo_vid.pack(side="left", padx=(0, 10))

        combo_cat_vid = ctk.CTkComboBox(
            fila_1,
            values=["Word", "Excel", "PowerPoint"],
            width=190,
            height=35,
            state="readonly"
        )
        combo_cat_vid.pack(side="right")
        combo_cat_vid.set("Word")

        fila_2 = ctk.CTkFrame(card_subir, fg_color="transparent")
        fila_2.pack(fill="x", padx=15, pady=(4, 12))

        lbl_archivo_vid = ctk.CTkLabel(
            fila_2,
            text="Ningún archivo de video seleccionado",
            font=("Segoe UI", 11),
            text_color="#9CA3AF"
        )
        lbl_archivo_vid.pack(side="left")

        def seleccionar_archivo_video():
            archivo = filedialog.askopenfilename(
                title="Seleccionar Video de Clase",
                filetypes=[("Videos", "*.mp4 *.mkv *.avi *.mov *.webm")]
            )
            if archivo:
                ruta_video_origen["valor"] = archivo
                lbl_archivo_vid.configure(
                    text=f"🎥 {os.path.basename(archivo)}",
                    text_color="#10B981"
                )

        ctk.CTkButton(
            fila_2,
            text="📁 Elegir Video",
            font=("Segoe UI", 11, "bold"),
            fg_color="#374151",
            hover_color="#4B5563",
            width=120,
            height=32,
            command=seleccionar_archivo_video
        ).pack(side="right", padx=(8, 0))

        header_lista = ctk.CTkFrame(frame_bg, fg_color="transparent")
        header_lista.pack(fill="x", padx=15, pady=(2, 6))

        ctk.CTkLabel(
            header_lista,
            text="Videos Publicados",
            font=("Segoe UI", 14, "bold"),
            text_color="#F5F5F7"
        ).pack(side="left")

        combo_filtro_admin = ctk.CTkComboBox(
            header_lista,
            values=["Todos", "Word", "Excel", "PowerPoint"],
            width=160,
            height=30,
            state="readonly",
            command=lambda _: refrescar_lista_videos_admin()
        )
        combo_filtro_admin.pack(side="right")
        combo_filtro_admin.set("Todos")

        scroll_videos = ctk.CTkScrollableFrame(frame_bg, fg_color="#1E1E2E", corner_radius=12, height=290)
        scroll_videos.pack(fill="both", expand=True, padx=15, pady=(0, 10))

        def refrescar_lista_videos_admin():
            for w in scroll_videos.winfo_children():
                w.destroy()

            cat_filtro = combo_filtro_admin.get()
            videos = self._cargar_catalogo_videos(cat_filtro)

            if not videos:
                ctk.CTkLabel(
                    scroll_videos,
                    text="No hay videos registrados en esta categoría.",
                    font=("Segoe UI", 12),
                    text_color="#9CA3AF"
                ).pack(pady=25)
                return

            for v in videos:
                fila = ctk.CTkFrame(scroll_videos, fg_color="#12121C", corner_radius=8)
                fila.pack(fill="x", pady=5, padx=6)

                info = (
                    f"[{v.get('categoria', 'General')}] {v.get('titulo', 'Sin título')}\n"
                    f"Archivo: {v.get('archivo', '')}  |  Subido por: {v.get('creado_por', 'Admin')}"
                )
                ctk.CTkLabel(
                    fila,
                    text=info,
                    font=("Segoe UI", 11, "bold"),
                    text_color="#E5E7EB",
                    justify="left"
                ).pack(side="left", padx=12, pady=8)

                def quitar_video(video_row=v):
                    if not messagebox.askyesno("Confirmar", "¿Deseas quitar este video del sistema?"):
                        return

                    vid_id = video_row.get("id")
                    cat_v = video_row.get("categoria", "Word")
                    nom_arch = video_row.get("archivo", "")
                    tit_v = video_row.get("titulo", "")

                    conexion = obtener_conexion()
                    if not conexion:
                        messagebox.showerror("Error de Conexión", "No se pudo conectar con MySQL.")
                        return

                    cursor = None
                    try:
                        cursor = conexion.cursor()
                        cursor.execute("DELETE FROM videos_clases WHERE id = %s", (vid_id,))
                        conexion.commit()

                        ruta_local = os.path.join(carpeta_videos, cat_v, nom_arch)
                        if nom_arch and os.path.exists(ruta_local):
                            try:
                                os.remove(ruta_local)
                            except Exception as e_file:
                                print(f"Aviso al borrar archivo local: {e_file}")

                        if self.usuario_actual:
                            registrar_auditoria(
                                self.usuario_actual.get("nombre", "Admin"),
                                f"Quitó el video '{tit_v}' ({cat_v}, ID {vid_id})"
                            )
                        refrescar_lista_videos_admin()
                    except Exception as e:
                        messagebox.showerror("Error al Quitar", f"No se pudo eliminar el registro: {e}")
                    finally:
                        if cursor:
                            cursor.close()
                        conexion.close()

                ctk.CTkButton(
                    fila,
                    text="🗑️ Quitar",
                    font=("Segoe UI", 11, "bold"),
                    fg_color="#EF4444",
                    hover_color="#DC2626",
                    width=95,
                    height=30,
                    command=quitar_video
                ).pack(side="right", padx=12, pady=8)

        def subir_video():
            titulo = entry_titulo_vid.get().strip()
            categoria = combo_cat_vid.get().strip()
            origen = ruta_video_origen["valor"]

            if not titulo or not origen:
                messagebox.showwarning("Datos Incompletos", "Ingresa un título y selecciona un archivo de video.")
                return

            if not os.path.exists(origen):
                messagebox.showerror("Error", "El archivo de video seleccionado no existe.")
                return

            conexion = obtener_conexion()
            if not conexion:
                messagebox.showerror("Error de Conexión", "No se pudo conectar con MySQL.")
                return

            ext = os.path.splitext(origen)[1].lower()
            sello = datetime.datetime.now().strftime("%Y%m%d%H%M%S%f")
            nombre_guardado = f"{categoria.lower()}_{sello}{ext}"
            destino = os.path.join(carpeta_videos, categoria, nombre_guardado)

            cursor = None
            try:
                shutil.copy2(origen, destino)
                autor = self.usuario_actual.get("nombre", "Administrador") if self.usuario_actual else "Administrador"
                autor_id = self.usuario_actual.get("id") if self.usuario_actual else None

                cursor = conexion.cursor()
                sql = """
                    INSERT INTO videos_clases (titulo, categoria, archivo, creado_por, usuario_id)
                    VALUES (%s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (titulo, categoria, nombre_guardado, autor, autor_id))
                conexion.commit()

                registrar_auditoria(
                    autor,
                    f"Subió video '{titulo}' en la categoría {categoria}"
                )

                entry_titulo_vid.delete(0, "end")
                ruta_video_origen["valor"] = None
                lbl_archivo_vid.configure(text="Ningún archivo de video seleccionado", text_color="#9CA3AF")
                messagebox.showinfo("¡Éxito!", f"Video registrado en {categoria}.")
                refrescar_lista_videos_admin()
            except Exception as e:
                if os.path.exists(destino):
                    try:
                        os.remove(destino)
                    except Exception:
                        pass
                messagebox.showerror("Error al Subir", f"No se pudo guardar el video: {e}")
            finally:
                if cursor:
                    cursor.close()
                conexion.close()

        ctk.CTkButton(
            fila_2,
            text="⬆️ Subir Video",
            font=("Segoe UI", 11, "bold"),
            fg_color="#10B981",
            hover_color="#059669",
            width=120,
            height=32,
            command=subir_video
        ).pack(side="right")

        refrescar_lista_videos_admin()

    def abrir_seccion_videos_estudiante(self):
        """Sección para que los estudiantes vean videos divididos en Word, Excel y PowerPoint"""
        carpeta_videos = self._obtener_carpeta_videos()

        ventana_est_vid = ctk.CTkToplevel(self)
        ventana_est_vid.title("Videoteca de Clases - Word, Excel y PowerPoint")
        ventana_est_vid.geometry("700x560")
        ventana_est_vid.resizable(False, False)
        ventana_est_vid.grab_set()

        frame_bg = ctk.CTkFrame(ventana_est_vid, fg_color="#12121C")
        frame_bg.pack(fill="both", expand=True, padx=15, pady=15)

        ctk.CTkLabel(
            frame_bg,
            text="🎓 Videoteca de Clases y Lecciones",
            font=("Segoe UI", 18, "bold"),
            text_color="#60A5FA"
        ).pack(pady=(12, 4))

        ctk.CTkLabel(
            frame_bg,
            text="Selecciona una categoría para ver los videos disponibles.",
            font=("Segoe UI", 12),
            text_color="#9CA3AF"
        ).pack(pady=(0, 10))

        tabview = ctk.CTkTabview(
            frame_bg,
            fg_color="#1E1E2E",
            segmented_button_fg_color="#12121C",
            segmented_button_selected_color="#3B82F6"
        )
        tabview.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        categorias = ["Word", "Excel", "PowerPoint"]
        todos_videos = self._cargar_catalogo_videos()

        for cat in categorias:
            tab = tabview.add(f"📹 {cat}")
            scroll_cat = ctk.CTkScrollableFrame(tab, fg_color="#12121C", corner_radius=10)
            scroll_cat.pack(fill="both", expand=True, padx=6, pady=6)

            vids_cat = [v for v in todos_videos if v.get("categoria") == cat]
            if not vids_cat:
                ctk.CTkLabel(
                    scroll_cat,
                    text=f"Aún no hay videos publicados en {cat}.",
                    font=("Segoe UI", 12),
                    text_color="#9CA3AF"
                ).pack(pady=30)
                continue

            for v in vids_cat:
                card = ctk.CTkFrame(scroll_cat, fg_color="#1E1E2E", corner_radius=8)
                card.pack(fill="x", pady=6, padx=6)

                fecha_txt = str(v.get("fecha_hora", ""))
                desc = f"🎬 {v.get('titulo', 'Lección')}\nPublicado: {fecha_txt}"
                ctk.CTkLabel(
                    card,
                    text=desc,
                    font=("Segoe UI", 12, "bold"),
                    text_color="#FFFFFF",
                    justify="left"
                ).pack(side="left", padx=14, pady=10)

                def reproducir_video(video_obj=v):
                    ruta_archivo = os.path.join(
                        carpeta_videos,
                        video_obj.get("categoria", cat),
                        video_obj.get("archivo", "")
                    )
                    if not os.path.exists(ruta_archivo):
                        messagebox.showerror("Archivo no encontrado", "El archivo de video no está disponible en el equipo.")
                        return
                    try:
                        if os.name == "nt":
                            os.startfile(ruta_archivo)
                        else:
                            import subprocess
                            subprocess.Popen(["xdg-open", ruta_archivo])

                        if self.usuario_actual:
                            registrar_auditoria(
                                self.usuario_actual.get("nombre", "Estudiante"),
                                f"Vio el video '{video_obj.get('titulo')}' ({video_obj.get('categoria')})"
                            )
                    except Exception as e:
                        messagebox.showerror("Error al reproducir", f"No se pudo abrir el video: {e}")

                ctk.CTkButton(
                    card,
                    text="▶️ Ver Video",
                    font=("Segoe UI", 12, "bold"),
                    fg_color="#10B981",
                    hover_color="#059669",
                    width=115,
                    height=34,
                    command=reproducir_video
                ).pack(side="right", padx=14, pady=10)

    def guardar_calificacion(self, modulo, puntaje, total):
        """Guarda la calificación del estudiante en la base de datos MySQL"""
        if not self.usuario_actual:
            return

        conexion = obtener_conexion()
        if conexion:
            try:
                cursor = conexion.cursor()
                sql = "INSERT INTO calificaciones (usuario_id, modulo, puntaje, total_preguntas) VALUES (%s, %s, %s, %s)"
                cursor.execute(sql, (self.usuario_actual['id'], modulo, puntaje, total))
                conexion.commit()
                cursor.close()
                conexion.close()
                registrar_auditoria(self.usuario_actual['nombre'], f"Completó módulo '{modulo}' con puntaje {puntaje}/{total}")
            except Exception as e:
                print(f"Error al guardar calificación: {e}")

    def guardar_resultado_estudiante(self, id_estudiante, modulo, puntaje_obtenido, total_preguntas, tipo):
        """
        Registra el puntaje en la base de datos.
        tipo: 'practica' o 'evaluacion'
        """
        conexion = obtener_conexion()
        if conexion:
            try:
                cursor = conexion.cursor()
                sql = """
                    INSERT INTO calificaciones (usuario_id, modulo, puntaje, total_preguntas, fecha_hora, tipo_intento) 
                    VALUES (%s, %s, %s, %s, NOW(), %s)
                """
                cursor.execute(sql, (id_estudiante, modulo, puntaje_obtenido, total_preguntas, tipo))
                conexion.commit()
                cursor.close()
                conexion.close()
                print("¡Calificación registrada con éxito!")
            except Exception as e:
                print(f"Error al registrar la calificación: {e}")

    def volver_al_panel_correcto(self):
        """Redirige estrictamente al panel que le corresponde según el rol del usuario actual"""
        if not self.usuario_actual:
            self.mostrar_login()
            return

        rol_id = self.usuario_actual.get('rol_id')

        # Mapeo estricto de seguridad por rol
        if rol_id == 4:  # Súper Usuario
            self.mostrar_panel_super_usuario()
        elif rol_id == 2:  # Administrador
            self.mostrar_panel_admin()
        elif rol_id == 3:  # Control de Estudio
            self.mostrar_panel_control_estudio()
        else:  # Estudiante (rol_id == 1)
            self.mostrar_panel_estudiante()

    def puede_gestionar_estado_usuario(self, usuario_objetivo_id, rol_objetivo_id):
        """
        SU (4): puede habilitar/inhabilitar roles 3, 2 y 1 (no a sí mismo ni a otro SU).
        Control de Estudios (3): puede habilitar/inhabilitar roles 2 y 1 (no a sí mismo, ni otro CE, ni SU).
        Admin (2): puede habilitar/inhabilitar rol 1 (no a sí mismo, ni otro Admin, ni CE, ni SU).
        """
        if not self.usuario_actual:
            return False

        rol_actual = int(self.usuario_actual.get("rol_id", 0))
        id_actual = int(self.usuario_actual.get("id", -1))

        if int(usuario_objetivo_id) == id_actual:
            return False

        return int(rol_objetivo_id) < rol_actual

    def alternar_estado_usuario(self, usuario_objetivo_id, nombre_objetivo, rol_objetivo_id, estado_actual, callback_refrescar=None):
        if not self.puede_gestionar_estado_usuario(usuario_objetivo_id, rol_objetivo_id):
            messagebox.showwarning(
                "Acción no permitida",
                "No tienes permisos jerárquicos para modificar el estado de esta cuenta."
            )
            if self.usuario_actual:
                registrar_auditoria(
                    self.usuario_actual.get("nombre", "Desconocido"),
                    f"Intento bloqueado de cambiar estado a '{nombre_objetivo}' (ID {usuario_objetivo_id}, Rol {rol_objetivo_id})"
                )
            return

        nuevo_estado = 0 if int(estado_actual) == 1 else 1
        conexion = obtener_conexion()
        if conexion:
            cursor = None
            try:
                cursor = conexion.cursor()
                cursor.execute("UPDATE usuarios SET activo = %s WHERE id = %s", (nuevo_estado, usuario_objetivo_id))
                conexion.commit()

                accion_str = "Habilitó" if nuevo_estado == 1 else "Inhabilitó"
                rol_actual = int(self.usuario_actual.get("rol_id", 0)) if self.usuario_actual else 0
                registrar_auditoria(
                    self.usuario_actual.get("nombre", "Sistema") if self.usuario_actual else "Sistema",
                    f"[Rol {rol_actual}] {accion_str} cuenta de '{nombre_objetivo}' (ID {usuario_objetivo_id})"
                )
            except Exception as e:
                messagebox.showerror("Error de Base de Datos", f"No se pudo actualizar el estado: {e}")
            finally:
                if cursor:
                    cursor.close()
                conexion.close()

        if callable(callback_refrescar):
            callback_refrescar()

        nuevo_estado = 0 if estado_actual else 1
        accion_legible = "Habilitó" if nuevo_estado == 1 else "Inhabilitó"

        conexion = obtener_conexion()
        if conexion:
            try:
                cursor = conexion.cursor()
                cursor.execute(
                    "UPDATE usuarios SET activo = %s WHERE id = %s",
                    (nuevo_estado, usuario_objetivo_id)
                )
                conexion.commit()
                cursor.close()
                conexion.close()

                registrar_auditoria(
                    self.usuario_actual.get("nombre", "Sistema"),
                    f"{accion_legible} cuenta de '{nombre_objetivo}' (ID {usuario_objetivo_id}, Rol {rol_objetivo_id})"
                )
                messagebox.showinfo("Listo", f"Se actualizó el estado de '{nombre_objetivo}'.")
                if callable(callback_refrescar):
                    callback_refrescar()
            except Exception as e:
                messagebox.showerror("Error de Base de Datos", f"No se pudo cambiar el estado: {e}")

    def liberar_todas_las_practicas(self):
        """Elimina los registros de bloqueo para que todos los estudiantes puedan volver a hacer las prácticas"""
        conexion = obtener_conexion()
        if conexion:
            try:
                cursor = conexion.cursor()
                cursor.execute("DELETE FROM estudiante_practica_estado")
                conexion.commit()
                cursor.close()
                conexion.close()
                print("¡Todas las prácticas han sido liberadas para los estudiantes!")
            except Exception as e:
                print(f"Error al liberar prácticas: {e}")

    def agregar_ejercicio_practica_admin(self, modulo, pregunta, op_a, op_b, op_c, op_d, correcta):
        """Permite al admin agregar un nuevo ejercicio al banco de prácticas"""
        conexion = obtener_conexion()
        if conexion:
            try:
                cursor = conexion.cursor()
                sql = """
                    INSERT INTO ejercicios_practica (modulo, pregunta, op_a, op_b, op_c, op_d, respuesta_correcta) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (modulo, pregunta, op_a, op_b, op_c, op_d, correcta))
                conexion.commit()
                cursor.close()
                conexion.close()
                print("¡Ejercicio de práctica agregado con éxito!")
            except Exception as e:
                print(f"Error al agregar práctica: {e}")

    def generar_respaldo_bd(self):
        """Genera un respaldo nativo (.sql) de la base de datos sistema_ofimática"""
        conexion = obtener_conexion()
        if not conexion:
            messagebox.showerror("Error de Conexión", "No se pudo conectar a la base de datos para generar el respaldo.")
            return

        archivo_destino = filedialog.asksaveasfilename(
            defaultextension=".sql",
            filetypes=[("Archivos SQL", "*.sql"), ("Todos los archivos", "*.*")],
            title="Guardar Respaldo de Base de Datos"
        )

        if not archivo_destino:
            return  

        try:
            cursor = conexion.cursor()
            cursor.execute("SHOW TABLES")
            tablas = [row[0] for row in cursor.fetchall()]

            with open(archivo_destino, "w", encoding="utf-8") as f:
                f.write("-- ==========================================================\n")
                f.write("-- Respaldo Automatizado - Sistema Educativo de Ofimática\n")
                f.write(f"-- Base de Datos: sistema_ofimática\n")
                f.write(f"-- Fecha y Hora: {datetime.datetime.now()}\n")
                f.write("-- ==========================================================\n\n")

                for tabla in tablas:
                    f.write(f"-- Estructura de la tabla `{tabla}`\n")
                    cursor.execute(f"SHOW CREATE TABLE `{tabla}`")
                    create_table_sql = cursor.fetchone()[1]
                    f.write(f"{create_table_sql};\n\n")

                    f.write(f"-- Datos de la tabla `{tabla}`\n")
                    cursor.execute(f"SELECT * FROM `{tabla}`")
                    filas = cursor.fetchall()

                    for fila in filas:
                        valores = []
                        for val in fila:
                            if val is None:
                                valores.append("NULL")
                            elif isinstance(val, (int, float)):
                                valores.append(str(val))
                            else:
                                val_str = str(val).replace("'", "''")
                                valores.append(f"'{val_str}'")
                        
                        cols = ", ".join([f"`{i[0]}`" for i in cursor.description])
                        vals_str = ", ".join(valores)
                        f.write(f"INSERT INTO `{tabla}` ({cols}) VALUES ({vals_str});\n")
                    f.write("\n\n")

            cursor.close()
            conexion.close()

            registrar_auditoria(self.usuario_actual["nombre"], f"Generó respaldo de base de datos en: {archivo_destino}")
            messagebox.showinfo("¡Respaldo Exitoso!", f"El respaldo se ha exportado correctamente en:\n\n{archivo_destino}")

        except Exception as e:
            messagebox.showerror("Error de Respaldo", f"Ocurrió un error al generar el respaldo: {e}")

    def generar_reporte_pdf(self):
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas

        archivo_destino = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("Archivos PDF", "*.pdf"), ("Todos los archivos", "*.*")],
            title="Guardar Reporte de Auditoría en PDF"
        )

        if not archivo_destino:
            return  

        try:
            conexion = obtener_conexion()
            if not conexion:
                messagebox.showerror("Error", "No hay conexión con la base de datos para extraer los registros.")
                return

            cursor = conexion.cursor(dictionary=True)
            cursor.execute("SELECT fecha_hora, usuario_afectado, accion FROM auditoria ORDER BY id DESC LIMIT 30")
            registros = cursor.fetchall()
            cursor.close()
            conexion.close()

            c = canvas.Canvas(archivo_destino, pagesize=letter)
            ancho, alto = letter

            c.setFont("Helvetica-Bold", 16)
            c.drawString(50, alto - 50, "Sistema Educativo de Ofimática")
            c.setFont("Helvetica", 12)
            c.drawString(50, alto - 70, "Reporte Oficial de Pistas de Auditoría del Sistema")
            
            c.setFont("Helvetica-Oblique", 9)
            c.drawString(50, alto - 85, f"Fecha de generación: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            c.setStrokeColorRGB(0.2, 0.2, 0.5)
            c.setLineWidth(1)
            c.line(50, alto - 95, ancho - 50, alto - 95)

            y = alto - 120
            c.setFont("Helvetica-Bold", 10)
            c.drawString(50, y, "Fecha / Hora")
            c.drawString(180, y, "Usuario")
            c.drawString(280, y, "Acción Registrada")
            
            y -= 15
            c.setLineWidth(0.5)
            c.line(50, y, ancho - 50, y)
            y -= 20

            c.setFont("Helvetica", 9)
            for reg in registros:
                if y < 50:  
                    c.showPage()
                    y = alto - 50
                
                fecha_str = str(reg['fecha_hora'])[:19]
                usuario_str = str(reg['usuario_afectado'])[:20]
                accion_str = str(reg['accion'])[:65]

                c.drawString(50, y, fecha_str)
                c.drawString(180, y, usuario_str)
                c.drawString(280, y, accion_str)
                y -= 18

            c.setFont("Helvetica-Oblique", 8)
            c.drawString(50, 30, "Documento generado automáticamente por el Sistema de Ofimática - Uso Institucional (TEG).")

            c.save()

            registrar_auditoria(self.usuario_actual["nombre"], f"Generó reporte PDF de auditoría en: {archivo_destino}")
            messagebox.showinfo("¡Reporte Exitoso!", f"El reporte en PDF se ha generado correctamente en:\n\n{archivo_destino}")

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el archivo PDF: {e}")

    def mostrar_manual_usuario(self):
        ventana_manual = ctk.CTkToplevel(self)
        ventana_manual.title("Manual de Usuario - Sistema Educativo de Ofimática")
        ventana_manual.geometry("700x580")
        ventana_manual.resizable(False, False)
        ventana_manual.grab_set()

        frame_bg = ctk.CTkFrame(ventana_manual, fg_color="#12121C")
        frame_bg.pack(fill="both", expand=True, padx=15, pady=15)

        lbl_titulo = ctk.CTkLabel(frame_bg, text="📖 Manual de Usuario del Sistema", font=("Segoe UI", 20, "bold"), text_color="#60A5FA")
        lbl_titulo.pack(pady=(15, 5))

        lbl_sub = ctk.CTkLabel(frame_bg, text="Guía de operación, jerarquía de roles y seguridad institucional", font=("Segoe UI", 12), text_color="#A0A0B0")
        lbl_sub.pack(pady=(0, 15))

        textbox_manual = ctk.CTkTextbox(frame_bg, font=("Segoe UI", 13), fg_color="#1E1E2E", text_color="#E2E8F0", corner_radius=12, wrap="word", padx=15, pady=15)
        textbox_manual.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        contenido_manual = """1. INTRODUCCIÓN
El Sistema Educativo de Ofimática es una herramienta interactiva diseñada para el aprendizaje de suites ofimáticas (Word, Excel, PowerPoint) bajo un estricto control de acceso basado en roles (RBAC) y auditoría institucional.

2. ACCESO AL SISTEMA Y SEGURIDAD
- El acceso está restringido al personal autorizado y estudiantes matriculados.
- Ingrese con sus credenciales institucionales (Usuario/Correo y Contraseña).
- Las transacciones críticas y cambios de estado quedan registrados en la bitácora de auditoría en tiempo real.

3. ROLES Y JERARQUÍA DE CREACIÓN DE CUENTAS

► SÚPER USUARIO (SU - Rol 4):
- Control total del sistema y auditoría global.
- Creación de cuentas: Puede registrar cuentas de Control de Estudios, Administradores y Estudiantes.
- Auditoría y Respaldo: Visualiza bitácoras en tiempo real, genera respaldos nativos de base de datos (.sql) y exporta reportes formales en PDF.

► CONTROL DE ESTUDIOS (Rol 3):
- Gestión Académica y de Cuentas.
- Creación de cuentas: Puede registrar cuentas de Administradores y Estudiantes.

► ADMINISTRADOR (Rol 2):
- Gestión Operativa.
- Creación de cuentas: Puede registrar exclusivamente cuentas de Estudiantes.
- Administración de módulos, contenidos y prácticas institucionales.

► ESTUDIANTE (Rol 1):
- Módulo de Aprendizaje: Acceso a Tarjetas de Memoria (Flashcards), Detective de Errores y Prácticas Libres de Ofimática.
- Consulta de Calificaciones y notas obtenidas en evaluaciones oficiales.

4. NAVEGACIÓN Y SOPORTE
- Utilice siempre el botón 'Volver a mi Panel' para asegurar una navegación limpia y protegida por los filtros de seguridad de rol.
- Cierre su sesión de manera segura mediante el botón 'Cerrar Sesión' al terminar sus labores."""

        textbox_manual.insert("0.0", contenido_manual)
        textbox_manual.configure(state="disabled")

        btn_cerrar = ctk.CTkButton(
            frame_bg, text="Entendido / Cerrar Manual", font=("Segoe UI", 13, "bold"), 
            fg_color="#6366F1", hover_color="#4F46E5", width=220, height=38, 
            command=ventana_manual.destroy
        )
        btn_cerrar.pack(pady=(0, 15))

    def __init__(self):
        super().__init__()

        self.title("Software Educativo de Ofimática")
        self.geometry("1000x680")
        self.minsize(900, 600)
        self.bind("<F11>", self.toggle_fullscreen)
        self.bind("<Escape>", self.salir_fullscreen)

        self.usuario_actual = None

        self.contenedor_principal = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.contenedor_principal.pack(fill="both", expand=True)

        self.mostrar_login()

    def limpiar_pantalla(self):
        for widget in self.contenedor_principal.winfo_children():
            widget.destroy()

    def crear_encabezado(self, titulo_pantalla, subtitulo=""):
        frame_top = ctk.CTkFrame(self.contenedor_principal, corner_radius=15, fg_color="#1E1E2E")
        frame_top.pack(fill="x", padx=20, pady=(15, 10))

        col_info = ctk.CTkFrame(frame_top, fg_color="transparent")
        col_info.pack(side="left", padx=20, pady=12)

        lbl_t = ctk.CTkLabel(col_info, text=titulo_pantalla, font=("Segoe UI", 18, "bold"), text_color="#F5F5F7")
        lbl_t.pack(anchor="w")

        if subtitulo:
            lbl_sub = ctk.CTkLabel(col_info, text=subtitulo, font=("Segoe UI", 11), text_color="#A0A0B0")
            lbl_sub.pack(anchor="w")

        btn_logout = ctk.CTkButton(
            frame_top, text="🔒 Cerrar Sesión", font=("Segoe UI", 12, "bold"),
            fg_color="#E74C3C", hover_color="#C0392B", corner_radius=10, height=32, width=120, 
            command=self.mostrar_login
        )
        btn_logout.pack(side="right", padx=10, pady=12)

        btn_manual_top = ctk.CTkButton(
            frame_top, text="📖 Manual", font=("Segoe UI", 12, "bold"),
            fg_color="#3B82F6", hover_color="#2563EB", corner_radius=10, height=32, width=100,
            command=self.mostrar_manual_usuario
        )
        btn_manual_top.pack(side="right", padx=(0, 5), pady=12)

    #......................
    # Pantalla: LOGIN
    #......................
    def mostrar_login(self):
        self.limpiar_pantalla()

        # Fondo general 
        self.configure(fg_color="#0F172A")

        # Tarjeta central 
        card_login = ctk.CTkFrame(
            self.contenedor_principal, 
            width=440, height=520, 
            corner_radius=24, 
            fg_color="#1E293B", 
            border_width=1, 
            border_color="#334155"
        )
        card_login.place(relx=0.5, rely=0.5, anchor="center")
        card_login.pack_propagate(False)

        # Icono superior 
        lbl_icono = ctk.CTkLabel(
            card_login, text="🎓", 
            font=("Segoe UI", 42)
        )
        lbl_icono.pack(pady=(35, 5))

        # Título principal
        lbl_titulo = ctk.CTkLabel(
            card_login, text="Sistema de Ofimática", 
            font=("Segoe UI", 22, "bold"), 
            text_color="#F8FAFC"
        )
        lbl_titulo.pack(pady=(0, 2))

        # Subtítulo explicativo
        lbl_sub = ctk.CTkLabel(
            card_login, text="Acceso Institucional Controlado", 
            font=("Segoe UI", 12), 
            text_color="#94A3B8"
        )
        lbl_sub.pack(pady=(0, 25))

        # Campo de Cédula/Usuario/ Correo
        self.entry_user = ctk.CTkEntry(
            card_login, placeholder_text="👤  Cédula, usuario o correo", 
            width=340, height=48, 
            font=("Segoe UI", 13),
            fg_color="#0F172A", border_color="#334155", corner_radius=12
        )
        self.entry_user.pack(pady=8)

        # Campo de Contraseña
        self.entry_pass = ctk.CTkEntry(
            card_login, placeholder_text="🔒  Contraseña de acceso", 
            show="*", width=340, height=48, 
            font=("Segoe UI", 13),
            fg_color="#0F172A", border_color="#334155", corner_radius=12
        )
        self.entry_pass.pack(pady=8)

        # Botón principal de ingreso
        btn_ingresar = ctk.CTkButton(
            card_login, text="Ingresar al Sistema", 
            font=("Segoe UI", 14, "bold"),
            fg_color="#6366F1", hover_color="#4F46E5", 
            width=340, height=48, corner_radius=12,
            command=self.validar_login
        )
        btn_ingresar.pack(pady=(20, 10))

        # Enlace secundario para el Manual de Usuario
        btn_ayuda_login = ctk.CTkButton(
            card_login, text="📖 Consultar Manual de Usuario", 
            font=("Segoe UI", 12),
            fg_color="transparent", text_color="#38BDF8", 
            hover_color="#334155", height=32,
            command=self.mostrar_manual_usuario
        )
        btn_ayuda_login.pack(pady=(0, 5))

        # Nota al pie de la tarjeta
        lbl_nota = ctk.CTkLabel(
            card_login, text="* Las cuentas son asignadas exclusivamente por Control de Estudios.", 
            font=("Segoe UI", 10, "italic"), 
            text_color="#64748B"
        )
        lbl_nota.pack(pady=5)

    def validar_login(self):
        usuario_ingresado = self.entry_user.get().strip()
        password_ingresado = self.entry_pass.get().strip()

        if not usuario_ingresado or not password_ingresado:
            messagebox.showwarning("Campos Vacíos", "Por favor ingresa tu cédula/usuario/correo y contraseña.")
            return

        conexion = obtener_conexion()
        if not conexion:
            messagebox.showerror("Error de Conexión", "No se pudo conectar a la base de datos MySQL (XAMPP).")
            return

        try:
            cursor = conexion.cursor(dictionary=True)

            query = """
                SELECT u.id, u.nombre, u.cedula, u.`año` AS anio, u.seccion, u.correo, u.clave, u.activo, u.rol_id, r.nombre AS rol 
                FROM usuarios u 
                JOIN roles r ON u.rol_id = r.id 
                WHERE u.cedula = %s OR u.nombre = %s OR u.correo = %s
                LIMIT 1
            """
            cursor.execute(query, (usuario_ingresado, usuario_ingresado, usuario_ingresado))

            usuario = cursor.fetchone()
            cursor.close()
            conexion.close()

            if not usuario:
                registrar_auditoria(usuario_ingresado, "Intento de inicio de sesión fallido: Usuario o cédula no registrado")
                messagebox.showerror("Acceso Denegado", f"La cédula, usuario o correo '{usuario_ingresado}' no está registrado.")
                return

            if usuario['clave'] != password_ingresado:
                registrar_auditoria(usuario['nombre'], "Intento de inicio de sesión fallido: Contraseña incorrecta")
                messagebox.showerror("Acceso Denegado", "La contraseña es incorrecta. Inténtalo de nuevo.")
                return

            if usuario.get('activo') == 0:
                registrar_auditoria(usuario['nombre'], "Intento de inicio de sesión fallido: Cuenta inhabilitada")
                messagebox.showwarning("Cuenta Inhabilitada", "Tu cuenta se encuentra inhabilitada por la administración.")
                return

            self.usuario_actual = usuario
            registrar_auditoria(usuario['nombre'], f"Inicio de sesión exitoso con rol ID {usuario['rol_id']}")

            # Enrutamiento por ID numérico
            rol_id = usuario['rol_id']

            if rol_id == 4:
                self.mostrar_panel_super_usuario()      # Súper Usuario
            elif rol_id == 3:
                self.mostrar_panel_control_estudio()    # Control de Estudio
            elif rol_id == 2:
                self.mostrar_panel_admin()              # Administrador
            else:
                self.mostrar_panel_estudiante()         # Estudiante (ID 1 o por defecto)

        except Exception as e:
            messagebox.showerror("Error del Sistema", f"Ocurrió un error al procesar el inicio de sesión:\n{e}")

    def cerrar_sesion(self):
        if hasattr(self, 'usuario_actual') and self.usuario_actual:
            registrar_auditoria(self.usuario_actual['nombre'], "Cerró sesión en el sistema")

        self.mostrar_pantalla_login()

    def guardar_envio_ejercicio(self, nombre_ejercicio, calificacion):
        
        # Registrar en la auditoría
        registrar_auditoria(
            self.usuario_actual['nombre'], 
            f"Envió el ejercicio '{nombre_ejercicio}' con calificación: {calificacion}"
        )

    def puede_cambiar_estado_a(self, usuario_objetivo_id, rol_objetivo_id):
        if not self.usuario_actual:
            return False
        id_actual = int(self.usuario_actual.get("id", -1))
        rol_actual = int(self.usuario_actual.get("rol_id", 0))

        # Nunca puede modificarse a sí mismo
        if int(usuario_objetivo_id) == id_actual:
            return False

        # Solo puede habilitar e inhabilitar roles de menor "rango"
        return int(rol_objetivo_id) < rol_actual

    def cambiar_estado_usuario_jerarquico(self, user_id, nombre_usuario, rol_objetivo_id, estado_actual, callback_refrescar=None):
        nombres_rol = {
            1: "Estudiante",
            2: "Administrador",
            3: "Control de Estudios",
            4: "Súper Usuario"
        }

        rol_actual_id = int(self.usuario_actual.get("rol_id", 0)) if self.usuario_actual else 0
        rol_actual_nombre = nombres_rol.get(rol_actual_id, f"Rol {rol_actual_id}")
        rol_objetivo_nombre = nombres_rol.get(int(rol_objetivo_id), f"Rol {rol_objetivo_id}")
        actor_nombre = self.usuario_actual.get("nombre", "Desconocido") if self.usuario_actual else "Desconocido"

        if not self.puede_cambiar_estado_a(user_id, rol_objetivo_id):
            messagebox.showwarning(
                "Acción Restringida",
                "No tienes permisos jerárquicos para habilitar o inhabilitar esta cuenta."
            )
            registrar_auditoria(
                actor_nombre,
                f"[{rol_actual_nombre}] Intento bloqueado de cambiar estado a '{nombre_usuario}' (ID {user_id}, {rol_objetivo_nombre})"
            )
            return

        nuevo_estado = 0 if int(estado_actual) == 1 else 1
        conexion = obtener_conexion()
        if conexion:
            cursor = None
            try:
                cursor = conexion.cursor()
                cursor.execute("UPDATE usuarios SET activo = %s WHERE id = %s", (nuevo_estado, user_id))
                conexion.commit()

                accion_str = "Habilitó" if nuevo_estado == 1 else "Inhabilitó"
                registrar_auditoria(
                    actor_nombre,
                    f"[{rol_actual_nombre}] {accion_str} la cuenta de '{nombre_usuario}' (ID {user_id}, {rol_objetivo_nombre})"
                )
            except Exception as e:
                messagebox.showerror("Error de Base de Datos", f"No se pudo actualizar el estado: {e}")
            finally:
                if cursor:
                    cursor.close()
                conexion.close()

        if callable(callback_refrescar):
            callback_refrescar()

    # .......................................................
    # NIVEL 4: Súper Usuario (SU)
    # .......................................................
    def mostrar_panel_super_usuario(self):
        self.limpiar_pantalla()
        self.crear_encabezado("Panel Súper Usuario (SU)", f"Usuario: {self.usuario_actual['nombre']}")

        # Contenedor principal con scroll
        scroll_main = ctk.CTkScrollableFrame(self.contenedor_principal, fg_color="transparent")
        scroll_main.pack(fill="both", expand=True, padx=15, pady=15)

        #Tarjeta Superior: menú de acciones y procesos del sistema
        card_auto = ctk.CTkFrame(scroll_main, corner_radius=16, fg_color="#1E1E2E", border_width=1, border_color="#2A2A3C")
        card_auto.pack(fill="x", padx=10, pady=(5, 15))

        f_top = ctk.CTkFrame(card_auto, fg_color="transparent")
        f_top.pack(fill="x", padx=20, pady=15)

        lbl_auto = ctk.CTkLabel(f_top, text="⚙️ Panel de Control y Procesos del Sistema", font=("Segoe UI", 15, "bold"), text_color="#F5F5F7")
        lbl_auto.pack(side="left")

        def ejecutar_accion_menu(opcion):
            if "Reporte PDF" in opcion:
                self.generar_reporte_pdf()
            elif "Respaldo" in opcion:
                self.generar_respaldo_bd()
            elif "Calificaciones" in opcion:
                self.ver_calificaciones_estudiantes()
            elif "Ejercicios" in opcion:
                self.abrir_gestionar_ejercicios()
            elif "Crear Nueva Cuenta" in opcion or "Crear Cuenta" in opcion:
                self.abrir_crear_usuario()

        # Menú desplegable
        menu_acciones = ctk.CTkOptionMenu(
            f_top,
            values=[
                "☰ Menú de Acciones",
                "📄 Generar Reporte PDF",
                "💾 Respaldo de Base de Datos",
                "📊 Ver Calificaciones",
                "🗑️ Ver / Quitar Ejercicios",
                "👤 Crear Nueva Cuenta"
            ],
            command=ejecutar_accion_menu,
            font=("Segoe UI", 12, "bold"),
            fg_color="#6366F1",
            button_color="#4F46E5",
            button_hover_color="#4338CA",
            width=230,
            height=38
        )
        menu_acciones.pack(side="right")

        #Tarjeta de gestión de cuentas
        card_users = ctk.CTkFrame(scroll_main, corner_radius=16, fg_color="#1E1E2E", border_width=1, border_color="#2A2A3C")
        card_users.pack(fill="x", padx=10, pady=(0, 15))

        header_users_frame = ctk.CTkFrame(card_users, fg_color="transparent")
        header_users_frame.pack(fill="x", padx=20, pady=(15, 10))

        lbl_sub_u = ctk.CTkLabel(header_users_frame, text="👥 Gestión y Control de Estado de Cuentas", font=("Segoe UI", 15, "bold"), text_color="#60A5FA")
        lbl_sub_u.pack(side="left")

        # Barra de búsqueda
        entry_buscar = ctk.CTkEntry(header_users_frame, placeholder_text="🔍 Buscar por nombre o correo...", width=250, height=32, fg_color="#12121C", border_color="#334155")
        entry_buscar.pack(side="right")

        frame_tabla_u = ctk.CTkScrollableFrame(card_users, fg_color="#12121C", corner_radius=10, height=180)
        frame_tabla_u.pack(fill="x", padx=20, pady=(0, 15))

        def cargar_tabla_usuarios(filtro=""):
            # Limpiar filas anteriores
            for widget in frame_tabla_u.winfo_children():
                widget.destroy()

            conexion = obtener_conexion()
            if conexion:
                try:
                    cursor = conexion.cursor(dictionary=True)
                    if filtro:
                        sql = """
                            SELECT u.id, u.nombre, u.correo, u.rol_id, r.nombre AS rol, u.activo 
                            FROM usuarios u 
                            JOIN roles r ON u.rol_id = r.id 
                            WHERE u.nombre LIKE %s OR u.correo LIKE %s 
                            LIMIT 30
                        """
                        cursor.execute(sql, (f"%{filtro}%", f"%{filtro}%"))
                    else:
                        sql = """
                            SELECT u.id, u.nombre, u.correo, u.rol_id, r.nombre AS rol, u.activo 
                            FROM usuarios u 
                            JOIN roles r ON u.rol_id = r.id 
                            LIMIT 30
                        """
                        cursor.execute(sql)

                    usuarios = cursor.fetchall()
                    cursor.close()
                    conexion.close()

                    if not usuarios:
                        lbl_vacio = ctk.CTkLabel(frame_tabla_u, text="No se encontraron usuarios registrados.", font=("Segoe UI", 12), text_color="#64748B")
                        lbl_vacio.pack(pady=20)
                        return

                    for u in usuarios:
                        frame_row = ctk.CTkFrame(frame_tabla_u, fg_color="#1E1E2E", corner_radius=8)
                        frame_row.pack(fill="x", pady=6, padx=5)

                        estado_str = "● ACTIVO" if u["activo"] == 1 else "○ INHABILITADO"
                        color_estado = "#10B981" if u["activo"] == 1 else "#F59E0B"

                        lbl_info = ctk.CTkLabel(frame_row, text=f"{u['nombre']} ({u['rol']})  —  {u['correo']}", font=("Segoe UI", 13, "bold"), text_color="#FFFFFF")
                        lbl_info.pack(side="left", padx=15, pady=10)

                        lbl_st = ctk.CTkLabel(frame_row, text=estado_str, font=("Segoe UI", 11, "bold"), text_color=color_estado)
                        lbl_st.pack(side="left", padx=10)

                        if self.puede_cambiar_estado_a(u["id"], u["rol_id"]):
                            texto_btn = "Inhabilitar" if u["activo"] == 1 else "Habilitar"
                            color_btn = "#EF4444" if u["activo"] == 1 else "#10B981"

                            btn_estado = ctk.CTkButton(
                                frame_row,
                                text=texto_btn,
                                font=("Segoe UI", 12, "bold"),
                                fg_color=color_btn,
                                width=110,
                                height=32,
                                corner_radius=6,
                                command=lambda id_u=u["id"], nom_u=u["nombre"], rol_u=u["rol_id"], act=u["activo"]: (
                                    self.cambiar_estado_usuario_jerarquico(
                                        id_u, nom_u, rol_u, act,
                                        lambda: cargar_tabla_usuarios(entry_buscar.get().strip())
                                    )
                                )
                            )
                            btn_estado.pack(side="right", padx=15, pady=8)
                        else:
                            btn_prot = ctk.CTkButton(
                                frame_row,
                                text="🔒 Protegido",
                                font=("Segoe UI", 12, "bold"),
                                fg_color="#334155",
                                text_color="#94A3B8",
                                state="disabled",
                                width=110,
                                height=32,
                                corner_radius=6
                            )
                            btn_prot.pack(side="right", padx=15, pady=8)

                except Exception as e:
                    print(f"Error al cargar usuarios: {e}")

        #tincula la caja de texto para filtrar en tiempo real
        entry_buscar.bind("<KeyRelease>", lambda event: cargar_tabla_usuarios(entry_buscar.get().strip()))

        #targa por defecto
        cargar_tabla_usuarios()

        #tarjeta de auditoría en tiempo real
        card_audit = ctk.CTkFrame(scroll_main, corner_radius=16, fg_color="#1E1E2E", border_width=1, border_color="#2A2A3C")
        card_audit.pack(fill="x", padx=10, pady=(0, 20))

        header_audit_frame = ctk.CTkFrame(card_audit, fg_color="transparent")
        header_audit_frame.pack(fill="x", padx=20, pady=(15, 10))

        ctk.CTkLabel(header_audit_frame, text="📊 Pistas de Auditoría en Tiempo Real", font=("Segoe UI", 15, "bold"), text_color="#60A5FA").pack(side="left")

        # barra de búsqueda de auditoría
        entry_buscar_audit = ctk.CTkEntry(header_audit_frame, placeholder_text="🔍 Buscar por usuario o acción...", width=260, height=32, fg_color="#12121C")
        entry_buscar_audit.pack(side="right")

        frame_list_audit = ctk.CTkScrollableFrame(card_audit, fg_color="#12121C", corner_radius=10, height=200)
        frame_list_audit.pack(fill="x", padx=20, pady=(0, 15))

        def cargar_tabla_auditoria(filtro=""):
            for widget in frame_list_audit.winfo_children():
                widget.destroy()

            conexion = obtener_conexion()
            if conexion:
                cursor = None
                try:
                    cursor = conexion.cursor(dictionary=True)
                    if filtro:
                        sql = """
                            SELECT fecha_hora, usuario_afectado, accion 
                            FROM auditoria 
                            WHERE usuario_afectado LIKE %s OR accion LIKE %s 
                            ORDER BY id DESC 
                            LIMIT 50
                        """
                        cursor.execute(sql, (f"%{filtro}%", f"%{filtro}%"))
                    else:
                        sql = """
                            SELECT fecha_hora, usuario_afectado, accion 
                            FROM auditoria 
                            ORDER BY id DESC 
                            LIMIT 50
                        """
                        cursor.execute(sql)

                    registros = cursor.fetchall()

                    if not registros:
                        ctk.CTkLabel(frame_list_audit, text="No se encontraron registros de auditoría coincidenes.", font=("Segoe UI", 12), text_color="#64748B").pack(pady=20)
                        return

                    for log in registros:
                        f_row = ctk.CTkFrame(frame_list_audit, fg_color="transparent")
                        f_row.pack(fill="x", pady=4)
                        texto_log = f"• [{log['fecha_hora']}]   Usuario: {log['usuario_afectado']}   ➜   {log['accion']}"
                        ctk.CTkLabel(f_row, text=texto_log, font=("Consolas", 11), text_color="#A0A0B0").pack(anchor="w", padx=10)

                except Exception as e:
                    print(f"Error al cargar auditoría: {e}")
                finally:
                    if cursor:
                        cursor.close()
                    conexion.close()

        #Vincula la caja de búsqueda en tiempo real
        entry_buscar_audit.bind("<KeyRelease>", lambda event: cargar_tabla_auditoria(entry_buscar_audit.get().strip()))

        #Carga inicial por defecto
        cargar_tabla_auditoria()

    def abrir_crear_usuario(self):
        rol_actual = self.usuario_actual.get('rol_id')

        if rol_actual == 4:  # Súper Usuario (SU)
            roles_permitidos = ["Estudiante", "Administrador", "Control de Estudios"]
            titulo_ventana = "Registrar Cuenta (Súper Usuario)"
            color_accent = "#8B5CF6"
        elif rol_actual == 3:  # Control de Estudios
            roles_permitidos = ["Estudiante", "Administrador"]
            titulo_ventana = "Registrar Cuenta (Control de Estudios)"
            color_accent = "#3B82F6"
        else:  # Administrador (rol_id == 2)
            roles_permitidos = ["Estudiante"]
            titulo_ventana = "Registrar Nuevo Estudiante"
            color_accent = "#10B981"

        ventana_crear = ctk.CTkToplevel(self)
        ventana_crear.title(titulo_ventana)
        ventana_crear.geometry("450x690")
        ventana_crear.resizable(False, False)
        ventana_crear.grab_set()

        frame_bg = ctk.CTkFrame(ventana_crear, fg_color="#12121C")
        frame_bg.pack(fill="both", expand=True, padx=15, pady=15)

        ctk.CTkLabel(
            frame_bg,
            text=f"👤 {titulo_ventana}",
            font=("Segoe UI", 16, "bold"),
            text_color=color_accent
        ).pack(pady=(12, 8))

        entry_nom = ctk.CTkEntry(
            frame_bg,
            placeholder_text="Nombre y Apellido",
            width=340,
            height=36,
            fg_color="#1E1E2E"
        )
        entry_nom.pack(pady=5)

        entry_ced = ctk.CTkEntry(
            frame_bg,
            placeholder_text="Cédula (ej. V-12345678)",
            width=340,
            height=36,
            fg_color="#1E1E2E"
        )
        entry_ced.pack(pady=5)

        entry_cor = ctk.CTkEntry(
            frame_bg,
            placeholder_text="Correo Institucional",
            width=340,
            height=36,
            fg_color="#1E1E2E"
        )
        entry_cor.pack(pady=5)

        entry_cla = ctk.CTkEntry(
            frame_bg,
            placeholder_text="Contraseña",
            show="*",
            width=340,
            height=36,
            fg_color="#1E1E2E"
        )
        entry_cla.pack(pady=5)

        # Contenedor exclusivo para año y sección que solo es visible para el Estudiante
        frame_estudiante = ctk.CTkFrame(frame_bg, fg_color="transparent")

        ctk.CTkLabel(
            frame_estudiante,
            text="Año:",
            font=("Segoe UI", 12),
            text_color="#A0A0B0"
        ).pack(anchor="w", padx=45, pady=(4, 0))

        combo_anio = ctk.CTkComboBox(
            frame_estudiante,
            values=["4to año", "5to año"],
            width=340,
            height=34,
            state="readonly"
        )
        combo_anio.pack(pady=4)
        combo_anio.set("4to año")

        ctk.CTkLabel(
            frame_estudiante,
            text="Sección:",
            font=("Segoe UI", 12),
            text_color="#A0A0B0"
        ).pack(anchor="w", padx=45, pady=(4, 0))

        combo_sec = ctk.CTkComboBox(
            frame_estudiante,
            values=["A", "B"],
            width=340,
            height=34,
            state="readonly"
        )
        combo_sec.pack(pady=4)
        combo_sec.set("A")

        #contenedor para el selector de rol
        frame_rol = ctk.CTkFrame(frame_bg, fg_color="transparent")
        frame_rol.pack(fill="x", pady=(6, 0))

        def actualizar_campos_por_rol(rol_seleccionado=None):
            rol_activo_form = rol_seleccionado if rol_seleccionado else "Estudiante"
            if rol_activo_form == "Estudiante":
                frame_estudiante.pack(fill="x", before=frame_rol)
            else:
                frame_estudiante.pack_forget()

        if len(roles_permitidos) > 1:
            ctk.CTkLabel(
                frame_rol,
                text="Seleccione el Rol a Asignar:",
                font=("Segoe UI", 12),
                text_color="#A0A0B0"
            ).pack(anchor="w", padx=45, pady=(4, 0))

            combo_rol = ctk.CTkComboBox(
                frame_rol,
                values=roles_permitidos,
                width=340,
                height=34,
                state="readonly",
                command=actualizar_campos_por_rol
            )
            combo_rol.pack(pady=4)
            combo_rol.set(roles_permitidos[0])
            actualizar_campos_por_rol(roles_permitidos[0])
        else:
            combo_rol = None
            ctk.CTkLabel(
                frame_rol,
                text="🔒 Rol Asignado: Estudiante (Institucional)",
                font=("Segoe UI", 12, "bold"),
                text_color="#10B981"
            ).pack(pady=(8, 4))
            actualizar_campos_por_rol("Estudiante")

        def registrar_cuenta_backend():
            nombre = entry_nom.get().strip()
            cedula = entry_ced.get().strip() or "N/D"
            correo = entry_cor.get().strip()
            clave = entry_cla.get().strip()

            if not nombre or not correo or not clave:
                messagebox.showwarning("Campos Vacíos", "Por favor completa todos los campos obligatorios.")
                return

            if combo_rol:
                rol_sel = combo_rol.get()
                rol_id_map = {
                    "Estudiante": 1,
                    "Administrador": 2,
                    "Control de Estudios": 3,
                    "Súper Usuario": 4
                }
                rol_id = rol_id_map.get(rol_sel, 1)
            else:
                rol_sel = "Estudiante"
                rol_id = 1

            #esto es para que solo se asigne año y sección si el rol es Estudiante
            if rol_sel == "Estudiante":
                anio = combo_anio.get().strip() or "N/D"
                seccion = combo_sec.get().strip() or "N/D"
            else:
                anio = "N/D"
                seccion = "N/D"

            conexion = obtener_conexion()
            if conexion:
                try:
                    cursor = conexion.cursor()
                    sql = """
                        INSERT INTO usuarios (nombre, correo, clave, rol_id, activo, cedula, `año`, seccion)
                        VALUES (%s, %s, %s, %s, 1, %s, %s, %s)
                    """
                    cursor.execute(sql, (nombre, correo, clave, rol_id, cedula, anio, seccion))
                    conexion.commit()
                    cursor.close()
                    conexion.close()

                    detalle_extra = f" (Cédula: {cedula}, Año: {anio}, Sección: {seccion})" if rol_sel == "Estudiante" else f" (Cédula: {cedula})"
                    registrar_auditoria(
                        self.usuario_actual['nombre'],
                        f"Creó cuenta de {rol_sel} para {nombre}{detalle_extra}"
                    )
                    messagebox.showinfo("¡Éxito!", f"La cuenta de {rol_sel} para {nombre} fue creada correctamente.")
                    ventana_crear.destroy()
                    self.volver_al_panel_correcto()
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo crear la cuenta: {e}")

        ctk.CTkButton(
            frame_bg,
            text="Crear Cuenta en el Sistema",
            font=("Segoe UI", 13, "bold"),
            fg_color=color_accent,
            hover_color="#7C3AED" if rol_actual == 4 else "#2563EB",
            width=240,
            height=40,
            command=registrar_cuenta_backend
        ).pack(side="bottom", pady=(10, 12))


    # .....................................
    # Nivel 3: Control De Estudio
    # .....................................
    def mostrar_panel_control_estudio(self):
        self.limpiar_pantalla()
        self.crear_encabezado("Panel Control de Estudio", f"Usuario: {self.usuario_actual['nombre']}")

        # Contenedor principal con Scroll 
        scroll_main = ctk.CTkScrollableFrame(self.contenedor_principal, fg_color="transparent")
        scroll_main.pack(fill="both", expand=True, padx=15, pady=15)

        #Tarjeta superior con el menú de acciones permitidas para el rol
        card_auto = ctk.CTkFrame(scroll_main, corner_radius=16, fg_color="#1E1E2E", border_width=1, border_color="#2A2A3C")
        card_auto.pack(fill="x", padx=10, pady=(5, 15))

        f_top = ctk.CTkFrame(card_auto, fg_color="transparent")
        f_top.pack(fill="x", padx=20, pady=15)

        lbl_auto = ctk.CTkLabel(f_top, text="📋 Menú de Control, Notas y Reportes", font=("Segoe UI", 15, "bold"), text_color="#F5F5F7")
        lbl_auto.pack(side="left")

        def ejecutar_accion_menu_ce(opcion):
            try:
                if menu_acciones_ce.winfo_exists():
                    menu_acciones_ce.set("☰ Menú de Acciones")
            except Exception:
                pass

            if "Reporte PDF" in opcion:
                self.generar_reporte_pdf()
            elif "Calificaciones" in opcion:
                self.ver_calificaciones_estudiantes()
            elif "Ver Banco de Ejercicios" in opcion:
                # método de solo lectura para los ejercicios
                self.ver_ejercicios_solo_lectura()
            elif "Crear Nueva Cuenta" in opcion:
                self.abrir_crear_usuario_control_estudio()

        #Menú exclusivo para control de estudios, que solo puede ver, más no cambiar nada
        menu_acciones_ce = ctk.CTkOptionMenu(
            f_top,
            values=[
                "☰ Menú de Acciones",
                "📄 Generar Reporte PDF",
                "📊 Ver Calificaciones",
                "👁️ Ver Banco de Ejercicios",
                "👤 Crear Nueva Cuenta"
            ],
            command=ejecutar_accion_menu_ce,
            font=("Segoe UI", 12, "bold"),
            fg_color="#3B82F6",
            button_color="#2563EB",
            button_hover_color="#1D4ED8",
            width=230,
            height=38
        )
        menu_acciones_ce.pack(side="right")
        menu_acciones_ce.set("☰ Menú de Acciones")

        #Tarjeta de visualización de calificaciones, solo puede leer gracias al "readonly"
        card_notes = ctk.CTkFrame(scroll_main, corner_radius=16, fg_color="#1E1E2E", border_width=1, border_color="#2A2A3C")
        card_notes.pack(fill="x", padx=10, pady=(0, 15))

        lbl_sub_n = ctk.CTkLabel(card_notes, text="📊 Registro General de Calificaciones (Solo Consulta)", font=("Segoe UI", 15, "bold"), text_color="#60A5FA")
        lbl_sub_n.pack(anchor="w", padx=20, pady=(15, 10))

        frame_tabla_n = ctk.CTkScrollableFrame(card_notes, fg_color="#12121C", corner_radius=10, height=220)
        frame_tabla_n.pack(fill="x", padx=20, pady=(0, 15))

        conexion = obtener_conexion()
        if conexion:
            try:
                cursor = conexion.cursor(dictionary=True)
                #Consulta de la base de datos
                cursor.execute("""
                    SELECT u.nombre AS estudiante, c.modulo, c.puntaje, c.total_preguntas, c.fecha_hora AS fecha 
                    FROM calificaciones c 
                    JOIN usuarios u ON c.usuario_id = u.id 
                    ORDER BY c.id DESC LIMIT 50
                """)
                calificaciones = cursor.fetchall()
                cursor.close()
                conexion.close()

                if calificaciones:
                    for cal in calificaciones:
                        f_row = ctk.CTkFrame(frame_tabla_n, fg_color="#1E1E2E", corner_radius=8)
                        f_row.pack(fill="x", pady=4, padx=5)

                        texto_cal = f"• Estudiante: {cal['estudiante']}  |  Módulo: {cal['modulo']}  |  Nota: {cal['puntaje']}/{cal['total_preguntas']}  |  Fecha: {cal['fecha']}"
                        lbl_c = ctk.CTkLabel(f_row, text=texto_cal, font=("Segoe UI", 12), text_color="#E2E8F0")
                        lbl_c.pack(side="left", padx=15, pady=8)
                else:
                    lbl_vacio = ctk.CTkLabel(frame_tabla_n, text="No hay calificaciones registradas aún.", font=("Segoe UI", 12), text_color="#A0A0B0")
                    lbl_vacio.pack(pady=20)
            except Exception as e:
                conexion.close()
                lbl_err = ctk.CTkLabel(frame_tabla_n, text=f"Error al cargar calificaciones: {e}", font=("Segoe UI", 12), text_color="#EF4444")
                lbl_err.pack(pady=20)

        #Tarjeta de gestión de cuentas, solo puede cambiar admins y estudiantes
        card_users_ce = ctk.CTkFrame(scroll_main, corner_radius=16, fg_color="#1E1E2E", border_width=1, border_color="#2A2A3C")
        card_users_ce.pack(fill="x", padx=10, pady=(0, 20))

        header_u_ce = ctk.CTkFrame(card_users_ce, fg_color="transparent")
        header_u_ce.pack(fill="x", padx=20, pady=(15, 10))

        ctk.CTkLabel(header_u_ce, text="👥 Control de Estado de Cuentas (Admin y Estudiantes)", font=("Segoe UI", 15, "bold"), text_color="#60A5FA").pack(side="left")

        entry_buscar_ce = ctk.CTkEntry(header_u_ce, placeholder_text="🔍 Buscar por nombre o correo...", width=250, height=32, fg_color="#12121C", border_color="#334155")
        entry_buscar_ce.pack(side="right")

        frame_tabla_u_ce = ctk.CTkScrollableFrame(card_users_ce, fg_color="#12121C", corner_radius=10, height=180)
        frame_tabla_u_ce.pack(fill="x", padx=20, pady=(0, 15))

        def cargar_tabla_usuarios_ce(filtro=""):
            for widget in frame_tabla_u_ce.winfo_children():
                widget.destroy()

            conn_u = obtener_conexion()
            if conn_u:
                try:
                    cur_u = conn_u.cursor(dictionary=True)
                    if filtro:
                        sql_u = """
                            SELECT u.id, u.nombre, u.correo, u.rol_id, r.nombre AS rol, u.activo 
                            FROM usuarios u 
                            JOIN roles r ON u.rol_id = r.id 
                            WHERE u.nombre LIKE %s OR u.correo LIKE %s 
                            LIMIT 30
                        """
                        cur_u.execute(sql_u, (f"%{filtro}%", f"%{filtro}%"))
                    else:
                        sql_u = """
                            SELECT u.id, u.nombre, u.correo, u.rol_id, r.nombre AS rol, u.activo 
                            FROM usuarios u 
                            JOIN roles r ON u.rol_id = r.id 
                            LIMIT 30
                        """
                        cur_u.execute(sql_u)

                    usuarios = cur_u.fetchall()
                    cur_u.close()
                    conn_u.close()

                    if not usuarios:
                        ctk.CTkLabel(frame_tabla_u_ce, text="No se encontraron usuarios registrados.", font=("Segoe UI", 12), text_color="#64748B").pack(pady=20)
                        return

                    for u in usuarios:
                        f_row = ctk.CTkFrame(frame_tabla_u_ce, fg_color="#1E1E2E", corner_radius=8)
                        f_row.pack(fill="x", pady=5, padx=5)

                        estado_str = "● ACTIVO" if u["activo"] == 1 else "○ INHABILITADO"
                        color_estado = "#10B981" if u["activo"] == 1 else "#F59E0B"

                        ctk.CTkLabel(f_row, text=f"{u['nombre']} ({u['rol']})  —  {u['correo']}", font=("Segoe UI", 12, "bold"), text_color="#FFFFFF").pack(side="left", padx=15, pady=8)
                        ctk.CTkLabel(f_row, text=estado_str, font=("Segoe UI", 11, "bold"), text_color=color_estado).pack(side="left", padx=10)

                        if self.puede_cambiar_estado_a(u["id"], u["rol_id"]):
                            texto_btn = "Inhabilitar" if u["activo"] == 1 else "Habilitar"
                            color_btn = "#EF4444" if u["activo"] == 1 else "#10B981"

                            ctk.CTkButton(
                                f_row,
                                text=texto_btn,
                                font=("Segoe UI", 12, "bold"),
                                fg_color=color_btn,
                                width=110,
                                height=30,
                                corner_radius=6,
                                command=lambda id_u=u["id"], nom_u=u["nombre"], rol_u=u["rol_id"], act=u["activo"]: (
                                    self.cambiar_estado_usuario_jerarquico(
                                        id_u, nom_u, rol_u, act,
                                        lambda: cargar_tabla_usuarios_ce(entry_buscar_ce.get().strip())
                                    )
                                )
                            ).pack(side="right", padx=15, pady=8)
                        else:
                            ctk.CTkButton(
                                f_row,
                                text="🔒 Protegido",
                                font=("Segoe UI", 12, "bold"),
                                fg_color="#334155",
                                text_color="#94A3B8",
                                state="disabled",
                                width=110,
                                height=30,
                                corner_radius=6
                            ).pack(side="right", padx=15, pady=8)

                except Exception as e:
                    print(f"Error al cargar usuarios en Control de Estudio: {e}")

        entry_buscar_ce.bind("<KeyRelease>", lambda event: cargar_tabla_usuarios_ce(entry_buscar_ce.get().strip()))
        cargar_tabla_usuarios_ce()

    def abrir_crear_usuario_control_estudio(self):
        #Permite a control de estudios crear solo cuentas de estudiantes y admins
        ventana_crear = ctk.CTkToplevel(self)
        ventana_crear.title("Crear Cuenta (Control de Estudio)")
        ventana_crear.geometry("450x670")
        ventana_crear.resizable(False, False)
        ventana_crear.grab_set()

        frame_bg = ctk.CTkFrame(ventana_crear, fg_color="#12121C")
        frame_bg.pack(fill="both", expand=True, padx=15, pady=15)

        ctk.CTkLabel(
            frame_bg,
            text="👤 Crear Cuenta (Estudiante / Admin)",
            font=("Segoe UI", 18, "bold"),
            text_color="#3B82F6"
        ).pack(pady=(12, 10))

        entry_nom = ctk.CTkEntry(
            frame_bg,
            placeholder_text="Nombre y Apellido",
            width=340,
            height=36,
            fg_color="#1E1E2E"
        )
        entry_nom.pack(pady=5)

        entry_ced = ctk.CTkEntry(
            frame_bg,
            placeholder_text="Cédula (ej. V-12345678)",
            width=340,
            height=36,
            fg_color="#1E1E2E"
        )
        entry_ced.pack(pady=5)

        entry_cor = ctk.CTkEntry(
            frame_bg,
            placeholder_text="Correo Institucional",
            width=340,
            height=36,
            fg_color="#1E1E2E"
        )
        entry_cor.pack(pady=5)

        entry_cla = ctk.CTkEntry(
            frame_bg,
            placeholder_text="Contraseña",
            show="*",
            width=340,
            height=36,
            fg_color="#1E1E2E"
        )
        entry_cla.pack(pady=5)

        #Contenedor para poner año y sección, solo si es estudiante
        frame_estudiante = ctk.CTkFrame(frame_bg, fg_color="transparent")

        ctk.CTkLabel(
            frame_estudiante,
            text="Año:",
            font=("Segoe UI", 12),
            text_color="#A0A0B0"
        ).pack(anchor="w", padx=45, pady=(4, 0))

        combo_anio = ctk.CTkComboBox(
            frame_estudiante,
            values=["4to año", "5to año"],
            width=340,
            height=34,
            state="readonly"
        )
        combo_anio.pack(pady=4)
        combo_anio.set("4to año")

        ctk.CTkLabel(
            frame_estudiante,
            text="Sección:",
            font=("Segoe UI", 12),
            text_color="#A0A0B0"
        ).pack(anchor="w", padx=45, pady=(4, 0))

        combo_sec = ctk.CTkComboBox(
            frame_estudiante,
            values=["A", "B"],
            width=340,
            height=34,
            state="readonly"
        )
        combo_sec.pack(pady=4)
        combo_sec.set("A")

        # Contenedor del selector de rol
        frame_rol = ctk.CTkFrame(frame_bg, fg_color="transparent")
        frame_rol.pack(fill="x", pady=(6, 0))

        def actualizar_campos_por_rol(rol_seleccionado=None):
            rol_activo = rol_seleccionado if rol_seleccionado else combo_rol.get()
            if rol_activo == "Estudiante":
                frame_estudiante.pack(fill="x", before=frame_rol)
            else:
                frame_estudiante.pack_forget()

        ctk.CTkLabel(
            frame_rol,
            text="Seleccione el Rol permitido:",
            font=("Segoe UI", 12),
            text_color="#A0A0B0"
        ).pack(anchor="w", padx=45, pady=(4, 0))

        #Esto RESTRINGE al control de estudios para que solo pueda crear admins o estudiantes
        combo_rol = ctk.CTkComboBox(
            frame_rol,
            values=["Estudiante", "Administrador"],
            width=340,
            height=34,
            state="readonly",
            command=actualizar_campos_por_rol
        )
        combo_rol.pack(pady=4)
        combo_rol.set("Estudiante")
        actualizar_campos_por_rol("Estudiante")

        def registrar_cuenta_ce():
            nombre = entry_nom.get().strip()
            cedula = entry_ced.get().strip() or "N/D"
            correo = entry_cor.get().strip()
            clave = entry_cla.get().strip()
            rol_sel = combo_rol.get()

            if not nombre or not correo or not clave:
                messagebox.showwarning("Campos Vacíos", "Por favor completa todos los campos obligatorios.")
                return

            if rol_sel == "Estudiante":
                anio = combo_anio.get().strip() or "N/D"
                seccion = combo_sec.get().strip() or "N/D"
            else:
                anio = "N/D"
                seccion = "N/D"

            rol_id_map = {"Estudiante": 1, "Administrador": 2}
            rol_id = rol_id_map.get(rol_sel, 1)

            conexion = obtener_conexion()
            if conexion:
                try:
                    cursor = conexion.cursor()
                    sql = """
                        INSERT INTO usuarios (nombre, correo, clave, rol_id, activo, cedula, `año`, seccion)
                        VALUES (%s, %s, %s, %s, 1, %s, %s, %s)
                    """
                    cursor.execute(sql, (nombre, correo, clave, rol_id, cedula, anio, seccion))
                    conexion.commit()
                    cursor.close()
                    conexion.close()

                    detalle_extra = f" (Cédula: {cedula}, Año: {anio}, Sección: {seccion})" if rol_sel == "Estudiante" else f" (Cédula: {cedula})"
                    registrar_auditoria(
                        self.usuario_actual['nombre'],
                        f"Creó cuenta institucional para {nombre} con rol {rol_sel}{detalle_extra}"
                    )

                    messagebox.showinfo("¡Éxito!", f"La cuenta para {nombre} fue creada correctamente.")
                    ventana_crear.destroy()
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo crear la cuenta: {e}")

        ctk.CTkButton(
            frame_bg,
            text="Registrar en el Sistema",
            font=("Segoe UI", 13, "bold"),
            fg_color="#3B82F6",
            hover_color="#2563EB",
            width=240,
            height=40,
            command=registrar_cuenta_ce
        ).pack(side="bottom", pady=(10, 12))

    def ver_ejercicios_solo_lectura(self):
        #Ventana emergente para visualizar el banco de ejercicios sin poder alterar nada
        ventana_ej = ctk.CTkToplevel(self)
        ventana_ej.title("Banco de Ejercicios (Solo Lectura)")
        ventana_ej.geometry("600x450")
        ventana_ej.grab_set()

        frame_bg = ctk.CTkFrame(ventana_ej, fg_color="#12121C")
        frame_bg.pack(fill="both", expand=True, padx=15, pady=15)

        ctk.CTkLabel(frame_bg, text="📚 Banco de Ejercicios Activos", font=("Segoe UI", 16, "bold"), text_color="#60A5FA").pack(pady=(10, 10))

        frame_lista = ctk.CTkScrollableFrame(frame_bg, fg_color="#1E1E2E", height=320)
        frame_lista.pack(fill="both", expand=True, padx=10, pady=10)

        conexion = obtener_conexion()
        if conexion:
            try:
                cursor = conexion.cursor(dictionary=True)
                cursor.execute("SELECT * FROM ejercicios_practica")
                ejercicios = cursor.fetchall()
                cursor.close()
                conexion.close()

                if ejercicios:
                    for ej in ejercicios:
                        lbl_e = ctk.CTkLabel(frame_lista, text=f"• [{ej.get('modulo', 'General')}] {ej.get('enunciado', 'Sin enunciado')}", font=("Segoe UI", 12), text_color="#E2E8F0", wraplength=520, justify="left")
                        lbl_e.pack(anchor="w", padx=10, pady=8)
                else:
                    ctk.CTkLabel(frame_lista, text="No hay ejercicios registrados en el sistema.", font=("Segoe UI", 12), text_color="#A0A0B0").pack(pady=20)
            except Exception as e:
                conexion.close()
                ctk.CTkLabel(frame_lista, text=f"Error al cargar ejercicios: {e}", font=("Segoe UI", 12), text_color="#EF4444").pack(pady=20)
    
    # .........................................................
    # Nivel 2: Administrador 
    # .........................................................
    def mostrar_panel_admin(self):
        self.limpiar_pantalla()
        self.crear_encabezado("Panel Administrador", f"Administrador: {self.usuario_actual['nombre']}")

        # Tarjeta superior con todos los botones de gestión académica y de cuentas
        card_acciones = ctk.CTkFrame(self.contenedor_principal, corner_radius=15, fg_color="#1E1E2E")
        card_acciones.pack(fill="x", padx=20, pady=(10, 10))

        lbl_acc = ctk.CTkLabel(card_acciones, text="⚙️ Opciones de Gestión Académica y de Cuentas", font=("Segoe UI", 15, "bold"), text_color="#F5F5F7")
        lbl_acc.pack(anchor="w", padx=20, pady=(15, 10))

        f_btns_admin = ctk.CTkFrame(card_acciones, fg_color="transparent", height=50)
        f_btns_admin.pack(fill="x", padx=15, pady=(0, 15))

        # Ver Calificaciones
        ctk.CTkButton(
            f_btns_admin, text="📊 Ver Calificaciones", font=("Segoe UI", 12, "bold"),
            fg_color="#3B82F6", hover_color="#2563EB", height=38, width=145,
            command=self.ver_calificaciones_estudiantes
        ).pack(side="left", padx=4)

        # Crear Ejercicio
        ctk.CTkButton(
            f_btns_admin, text="➕ Crear Ejercicio", font=("Segoe UI", 12, "bold"),
            fg_color="#10B981", hover_color="#059669", height=38, width=135,
            command=self.abrir_crear_ejercicio
        ).pack(side="left", padx=4)

        # Quitar / ver ejercicios
        ctk.CTkButton(
            f_btns_admin, text="🗑️ Quitar Ejercicios", font=("Segoe UI", 12, "bold"),
            fg_color="#EF4444", hover_color="#DC2626", height=38, width=135,
            command=self.abrir_gestionar_ejercicios
        ).pack(side="left", padx=4)

        # Crear clase
        ctk.CTkButton(
            f_btns_admin, text="📝 Crear Clase", font=("Segoe UI", 12, "bold"),
            fg_color="#6366F1", hover_color="#4F46E5", height=38, width=125,
            command=self.abrir_creador_clase_ia
        ).pack(side="left", padx=4)

        # Quitar / ver clases
        ctk.CTkButton(
            f_btns_admin, text="🗑️ Quitar Clases", font=("Segoe UI", 12, "bold"),
            fg_color="#DC2626", hover_color="#B91C1C", height=38, width=125,
            command=self.abrir_gestionar_clases
        ).pack(side="left", padx=4)

        # Gestionar Videos (Word, Excel, PowerPoint)
        ctk.CTkButton(
            f_btns_admin, text="🎬 Videos", font=("Segoe UI", 12, "bold"),
            fg_color="#0EA5E9", hover_color="#0284C7", height=38, width=115,
            command=self.abrir_gestionar_videos_admin
        ).pack(side="left", padx=4)

        # Crear cuenta
        ctk.CTkButton(
            f_btns_admin, text="👤 Crear Cuenta", font=("Segoe UI", 12, "bold"),
            fg_color="#8B5CF6", hover_color="#7C3AED", height=38, width=125,
            command=self.abrir_crear_usuario
        ).pack(side="left", padx=4)

        # Liberar prácticas
        ctk.CTkButton(
            f_btns_admin, text="🔓 Liberar Prácticas", font=("Segoe UI", 12, "bold"),
            fg_color="#F59E0B", hover_color="#D97706", height=38, width=135,
            command=self.liberar_todas_las_practicas
        ).pack(side="left", padx=4)

        # Tarjeta de gestión de usuarios
        card_users = ctk.CTkFrame(self.contenedor_principal, corner_radius=15, fg_color="#1E1E2E")
        card_users.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        lbl_sub = ctk.CTkLabel(card_users, text="👥 Control de Estado de Cuentas (Solo Estudiantes)", font=("Segoe UI", 15, "bold"), text_color="#60A5FA")
        lbl_sub.pack(anchor="w", padx=20, pady=(15, 10))

        frame_tabla = ctk.CTkScrollableFrame(card_users, fg_color="#12121C", corner_radius=10)
        frame_tabla.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        conexion = obtener_conexion()
        if conexion:
            try:
                cursor = conexion.cursor(dictionary=True)
                cursor.execute("SELECT u.id, u.nombre, u.correo, r.nombre AS rol, u.activo, u.rol_id FROM usuarios u JOIN roles r ON u.rol_id = r.id")
                usuarios = cursor.fetchall()
                cursor.close()
                conexion.close()

                for u in usuarios:
                    frame_row = ctk.CTkFrame(frame_tabla, fg_color="#1E1E2E", corner_radius=8)
                    frame_row.pack(fill="x", pady=5, padx=5)

                    estado_str = "● ACTIVO" if u["activo"] == 1 else "○ INHABILITADO"
                    color_estado = "#10B981" if u["activo"] == 1 else "#F59E0B"

                    lbl_info = ctk.CTkLabel(frame_row, text=f"{u['nombre']} ({u['rol']})  —  {u['correo']}", font=("Segoe UI", 13, "bold"), text_color="#FFFFFF")
                    lbl_info.pack(side="left", padx=15, pady=10)

                    lbl_st = ctk.CTkLabel(frame_row, text=estado_str, font=("Segoe UI", 11, "bold"), text_color=color_estado)
                    lbl_st.pack(side="left", padx=10)

                    # Esto le impide al admin habilitar o inhabilitar cuentas que no sean estudiantes
                    if self.puede_cambiar_estado_a(u["id"], u["rol_id"]):
                        texto_btn = "Inhabilitar" if u["activo"] == 1 else "Habilitar"
                        color_btn = "#EF4444" if u["activo"] == 1 else "#10B981"

                        btn_estado = ctk.CTkButton(
                            frame_row,
                            text=texto_btn,
                            font=("Segoe UI", 12, "bold"),
                            fg_color=color_btn,
                            width=110,
                            height=30,
                            corner_radius=6,
                            command=lambda id_u=u["id"], nom_u=u["nombre"], rol_u=u["rol_id"], act=u["activo"]: (
                                self.cambiar_estado_usuario_jerarquico(id_u, nom_u, rol_u, act, self.mostrar_panel_admin)
                            )
                        )
                    else:
                        btn_estado = ctk.CTkButton(
                            frame_row,
                            text="🔒 Protegido",
                            font=("Segoe UI", 12, "bold"),
                            fg_color="#4B5563",
                            text_color="#9CA3AF",
                            width=110,
                            height=30,
                            corner_radius=6,
                            state="disabled"
                        )

                    btn_estado.pack(side="right", padx=15, pady=8)

            except Exception as e:
                print(f"Error al cargar usuarios en panel admin: {e}")

    def cambiar_estado_usuario(self, user_id, estado_actual):
        conexion = obtener_conexion()
        nombre_obj = f"ID {user_id}"
        rol_obj = 99
        if conexion:
            try:
                cursor = conexion.cursor(dictionary=True)
                cursor.execute("SELECT nombre, rol_id FROM usuarios WHERE id = %s", (user_id,))
                usuario_objetivo = cursor.fetchone()
                cursor.close()
                conexion.close()
                if usuario_objetivo:
                    nombre_obj = usuario_objetivo.get("nombre", nombre_obj)
                    rol_obj = usuario_objetivo.get("rol_id", rol_obj)
            except Exception as e:
                print(f"Error al consultar usuario objetivo: {e}")

        self.cambiar_estado_usuario_jerarquico(user_id, nombre_obj, rol_obj, estado_actual, self.mostrar_panel_admin)

    def ver_calificaciones_estudiantes(self):
        self.limpiar_pantalla()
        self.crear_encabezado("Gestión de Calificaciones y Prácticas", f"Usuario: {self.usuario_actual['nombre']}")

        scroll_cal = ctk.CTkScrollableFrame(self.contenedor_principal, fg_color="transparent")
        scroll_cal.pack(fill="both", expand=True, padx=15, pady=15)

        tabview = ctk.CTkTabview(scroll_cal, fg_color="#1E1E2E", segmented_button_fg_color="#12121C", segmented_button_selected_color="#6366F1")
        tabview.pack(fill="both", expand=True, padx=10, pady=10)

        tab_evaluaciones = tabview.add("📝 Notas Académicas (Evaluaciones)")
        tab_practicas = tabview.add("🎯 Puntajes de Práctica Libre")

        frame_tabla_eval = ctk.CTkScrollableFrame(tab_evaluaciones, fg_color="#12121C", height=350)
        frame_tabla_eval.pack(fill="both", expand=True, padx=5, pady=5)

        frame_tabla_prac = ctk.CTkScrollableFrame(tab_practicas, fg_color="#12121C", height=350)
        frame_tabla_prac.pack(fill="both", expand=True, padx=5, pady=5)

        conexion = obtener_conexion()
        if conexion:
            try:
                cursor = conexion.cursor(dictionary=True)

                # Evaluaciones oficiales
                cursor.execute("""
                    SELECT u.nombre, u.cedula, u.año, u.seccion, c.modulo, c.puntaje, c.total_preguntas, c.fecha_hora 
                    FROM calificaciones c 
                    JOIN usuarios u ON c.usuario_id = u.id 
                    WHERE c.tipo_intento = 'evaluacion' 
                    ORDER BY c.id DESC
                """)
                evaluaciones = cursor.fetchall()

                if not evaluaciones:
                    ctk.CTkLabel(frame_tabla_eval, text="No hay registros de evaluaciones oficiales.", font=("Segoe UI", 12), text_color="#9CA3AF").pack(pady=20)
                else:
                    for ev in evaluaciones:
                        row = ctk.CTkFrame(frame_tabla_eval, fg_color="#1E1E2E", corner_radius=6)
                        row.pack(fill="x", pady=4, padx=5)
                        info_eval = (
                            f"Estudiante: {ev['nombre']} | Cédula: {ev.get('cedula', 'N/D')} | "
                            f"Año: {ev.get('año', 'N/D')} | Sección: {ev.get('seccion', 'N/D')}\n"
                            f"Módulo: {ev['modulo']} | Nota: {ev['puntaje']}/{ev['total_preguntas']} | Fecha: {ev['fecha_hora']}"
                        )
                        ctk.CTkLabel(row, text=info_eval, font=("Segoe UI", 12), text_color="#FFFFFF", justify="left").pack(anchor="w", padx=15, pady=10)

                # Prácticas Libres
                cursor.execute("""
                    SELECT u.nombre, u.cedula, u.año, u.seccion, c.modulo, c.puntaje, c.total_preguntas, c.fecha_hora 
                    FROM calificaciones c 
                    JOIN usuarios u ON c.usuario_id = u.id 
                    WHERE c.tipo_intento = 'practica' 
                    ORDER BY c.id DESC
                """)
                practicas = cursor.fetchall()
                cursor.close()
                conexion.close()

                if not practicas:
                    ctk.CTkLabel(frame_tabla_prac, text="No hay registros de prácticas libres.", font=("Segoe UI", 12), text_color="#9CA3AF").pack(pady=20)
                else:
                    for pr in practicas:
                        row_p = ctk.CTkFrame(frame_tabla_prac, fg_color="#1E1E2E", corner_radius=6)
                        row_p.pack(fill="x", pady=4, padx=5)
                        info_prac = (
                            f"Estudiante: {pr['nombre']} | Cédula: {pr.get('cedula', 'N/D')} | "
                            f"Año: {pr.get('año', 'N/D')} | Sección: {pr.get('seccion', 'N/D')}\n"
                            f"Módulo: {pr['modulo']} | Puntaje: {pr['puntaje']}/{pr['total_preguntas']} | Fecha: {pr['fecha_hora']}"
                        )
                        ctk.CTkLabel(row_p, text=info_prac, font=("Segoe UI", 12), text_color="#FFFFFF", justify="left").pack(anchor="w", padx=15, pady=10)

            except Exception as e:
                print(f"Error al cargar calificaciones: {e}")

        # botón de retorno al panel
        ctk.CTkButton(
            scroll_cal, text="← Volver a mi Panel", fg_color="#4B5563", 
            hover_color="#374151", width=220, height=40,
            command=self.volver_al_panel_correcto
        ).pack(pady=20)

    def abrir_crear_ejercicio(self):
        ventana_ej = ctk.CTkToplevel(self)
        ventana_ej.title("Crear Nuevo Ejercicio Académico")
        ventana_ej.geometry("500x620")
        ventana_ej.resizable(False, False)
        ventana_ej.grab_set()

        frame_bg = ctk.CTkScrollableFrame(ventana_ej, fg_color="#12121C")
        frame_bg.pack(fill="both", expand=True, padx=15, pady=15)

        ctk.CTkLabel(frame_bg, text="➕ Crear Ejercicio por Categoría", font=("Segoe UI", 18, "bold"), text_color="#10B981").pack(pady=(10, 15))

        ctk.CTkLabel(frame_bg, text="Seleccione el Módulo (Categoría):", font=("Segoe UI", 12), text_color="#A0A0B0").pack(anchor="w", padx=15, pady=(0, 2))
        combo_modulo = ctk.CTkComboBox(frame_bg, values=["Word", "Excel", "PowerPoint", "Atajos de Teclado"], width=400, height=35, state="readonly")
        combo_modulo.pack(pady=(0, 10))

        ctk.CTkLabel(frame_bg, text="Tipo de Ejercicio:", font=("Segoe UI", 12), text_color="#A0A0B0").pack(anchor="w", padx=15, pady=(0, 2))
        combo_tipo = ctk.CTkComboBox(frame_bg, values=["Selección Simple (A-D)", "Verdadero o Falso", "Combinación de Teclas"], width=400, height=35, state="readonly", 
                                     command=lambda choice: actualizar_campos_tipo(choice))
        combo_tipo.pack(pady=(0, 10))

        ctk.CTkLabel(frame_bg, text="Enunciado o Pregunta:", font=("Segoe UI", 12), text_color="#A0A0B0").pack(anchor="w", padx=15, pady=(0, 2))
        entry_pregunta = ctk.CTkTextbox(frame_bg, width=400, height=70, fg_color="#1E1E2E", text_color="#FFFFFF")
        entry_pregunta.pack(pady=(0, 10))

        frame_respuestas = ctk.CTkFrame(frame_bg, fg_color="transparent")
        frame_respuestas.pack(fill="x", padx=15, pady=5)

        var_op_a = ctk.CTkEntry(frame_respuestas, placeholder_text="Opción A", width=400, height=32)
        var_op_b = ctk.CTkEntry(frame_respuestas, placeholder_text="Opción B", width=400, height=32)
        var_op_c = ctk.CTkEntry(frame_respuestas, placeholder_text="Opción C", width=400, height=32)
        var_op_d = ctk.CTkEntry(frame_respuestas, placeholder_text="Opción D", width=400, height=32)
        
        lbl_correcta_txt = ctk.CTkLabel(frame_respuestas, text="Letra Correcta:", font=("Segoe UI", 12, "bold"), text_color="#3B82F6")
        var_correcta_sel = ctk.CTkComboBox(frame_respuestas, values=["A", "B", "C", "D"], width=400, height=32)

        combo_vf = ctk.CTkComboBox(frame_respuestas, values=["Verdadero (V)", "Falso (F)"], width=400, height=32)
        entry_teclas = ctk.CTkEntry(frame_respuestas, placeholder_text="Ej: Ctrl+g (o Ctrl+c)", width=400, height=32)

        def actualizar_campos_tipo(tipo):
            for widget in frame_respuestas.winfo_children():
                widget.pack_forget()

            if "Selección" in tipo:
                var_op_a.pack(pady=4)
                var_op_b.pack(pady=4)
                var_op_c.pack(pady=4)
                var_op_d.pack(pady=4)
                lbl_correcta_txt.pack(anchor="w", pady=(8, 2))
                var_correcta_sel.pack(pady=4)
            elif "Verdadero" in tipo:
                ctk.CTkLabel(frame_respuestas, text="Seleccione si es Verdadero o Falso:", font=("Segoe UI", 12, "bold"), text_color="#3B82F6").pack(anchor="w", pady=(5, 2))
                combo_vf.pack(pady=5)
            elif "Teclas" in tipo:
                ctk.CTkLabel(frame_respuestas, text="Atajo exacto (ej. ctrl+g, ctrl+c):", font=("Segoe UI", 12, "bold"), text_color="#3B82F6").pack(anchor="w", pady=(5, 2))
                entry_teclas.pack(pady=5)

        actualizar_campos_tipo("Selección Simple (A-D)")

        def guardar_ejercicio_admin():
            mod = combo_modulo.get()
            tipo_sel = combo_tipo.get()
            preg = entry_pregunta.get("0.0", "end").strip()

            if not preg:
                messagebox.showwarning("Campo Vacío", "Por favor ingresa la pregunta.")
                return

            tipo_db = "seleccion"
            op_a, op_b, op_c, op_d, correcta, resp_vf, comb_teclas = "", "", "", "", "", "", ""

            if "Selección" in tipo_sel:
                tipo_db = "seleccion"
                op_a = var_op_a.get().strip()
                op_b = var_op_b.get().strip()
                op_c = var_op_c.get().strip()
                op_d = var_op_d.get().strip()
                correcta = var_correcta_sel.get().strip()
            elif "Verdadero" in tipo_sel:
                tipo_db = "v_f"
                resp_vf = "V" if "Verdadero" in combo_vf.get() else "F"
            elif "Teclas" in tipo_sel:
                tipo_db = "teclas"
                comb_teclas = entry_teclas.get().strip().lower()

            conexion = obtener_conexion()
            if conexion:
                try:
                    cursor = conexion.cursor()
                    sql = """
                        INSERT INTO ejercicios_practica (modulo, pregunta, op_a, op_b, op_c, op_d, respuesta_correcta, tipo_ejercicio, respuesta_vf, combinacion_teclas) 
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """
                    cursor.execute(sql, (mod, preg, op_a, op_b, op_c, op_d, correcta, tipo_db, resp_vf, comb_teclas))
                    conexion.commit()
                    cursor.close()
                    conexion.close()
                    messagebox.showinfo("¡Éxito!", "Ejercicio creado y categorizado con éxito.")
                    ventana_ej.destroy()
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo guardar: {e}")

        ctk.CTkButton(
            frame_bg, text="Guardar Ejercicio", font=("Segoe UI", 13, "bold"), 
            fg_color="#10B981", hover_color="#059669", width=220, height=40, 
            command=guardar_ejercicio_admin
        ).pack(pady=20)

    def abrir_gestionar_ejercicios(self):
        v_ges = ctk.CTkToplevel(self)
        v_ges.title("Gestionar y Eliminar Ejercicios")
        v_ges.geometry("650x550")
        v_ges.grab_set()

        frame_bg = ctk.CTkFrame(v_ges, fg_color="#12121C")
        frame_bg.pack(fill="both", expand=True, padx=15, pady=15)

        ctk.CTkLabel(frame_bg, text="🗑️ Gestión de Ejercicios Prácticos", font=("Segoe UI", 16, "bold"), text_color="#EF4444").pack(pady=(10, 5))
        ctk.CTkLabel(frame_bg, text="Visualiza los ejercicios creados y elimínalos si es necesario.", font=("Segoe UI", 11), text_color="#9CA3AF").pack(pady=(0, 10))

        scroll_ej = ctk.CTkScrollableFrame(frame_bg, fg_color="transparent", width=580, height=400)
        scroll_ej.pack(fill="both", expand=True, padx=10, pady=10)

        def cargar_lista_ejercicios():
            for w in scroll_ej.winfo_children():
                w.destroy()

            conexion = obtener_conexion()
            if conexion:
                try:
                    cursor = conexion.cursor(dictionary=True)
                    cursor.execute("SELECT id, pregunta AS titulo, modulo FROM ejercicios_practica ORDER BY id DESC")
                    ejercicios = cursor.fetchall()
                    cursor.close()
                    conexion.close()

                    if not ejercicios:
                        ctk.CTkLabel(scroll_ej, text="No hay ejercicios registrados actualmente.", font=("Segoe UI", 12), text_color="#64748B").pack(pady=20)
                        return

                    for ej in ejercicios:
                        card = ctk.CTkFrame(scroll_ej, fg_color="#1E1E2E", corner_radius=8)
                        card.pack(fill="x", pady=6, padx=5)

                        info_txt = f"[{ej.get('modulo', 'General').upper()}] {ej['titulo']}"
                        ctk.CTkLabel(card, text=info_txt, font=("Segoe UI", 12, "bold"), text_color="#FFFFFF", wraplength=420, justify="left").pack(side="left", padx=15, pady=12)

                        def eliminar_ejercicio(id_ej, titulo_ej):
                            if messagebox.askyesno("Confirmar Eliminación", f"¿Deseas eliminar el ejercicio:\n\n'{titulo_ej}'?"):
                                con_del = obtener_conexion()
                                if con_del:
                                    try:
                                        cur_del = con_del.cursor()
                                        cur_del.execute("DELETE FROM ejercicios WHERE id = %s", (id_ej,))
                                        con_del.commit()
                                        cur_del.close()
                                        con_del.close()
                                        
                                        registrar_auditoria(self.usuario_actual['nombre'], f"Eliminó el ejercicio ID #{id_ej}")
                                        messagebox.showinfo("Eliminado", "El ejercicio ha sido eliminado con éxito.")
                                        cargar_lista_ejercicios()
                                    except Exception as e:
                                        messagebox.showerror("Error", f"No se pudo eliminar: {e}")

                        ctk.CTkButton(
                            card, text="🗑️ Eliminar", font=("Segoe UI", 11, "bold"),
                            fg_color="#EF4444", hover_color="#DC2626", width=100, height=32,
                            command=lambda ide=ej['id'], tite=ej['titulo']: eliminar_ejercicio(ide, tite)
                        ).pack(side="right", padx=15, pady=10)

                except Exception as e:
                    print(f"Error al listar ejercicios: {e}")

        cargar_lista_ejercicios()

    def abrir_creador_clase_ia(self):
        # Ventana para que el admin cree y publique clases de forma manual con texto e imágenes
        ventana_manual = ctk.CTkToplevel(self)
        ventana_manual.title("Creador Manual de Clases y Tutoriales")
        ventana_manual.geometry("650x700")
        ventana_manual.resizable(False, False)
        ventana_manual.grab_set()

        self.ruta_imagen_seleccionada = None

        frame_bg = ctk.CTkFrame(ventana_manual, fg_color="#12121C")
        frame_bg.pack(fill="both", expand=True, padx=15, pady=15)

        ctk.CTkLabel(frame_bg, text="📝 Creador y Publicador de Clases Manuales", font=("Segoe UI", 18, "bold"), text_color="#3B82F6").pack(pady=(15, 5))
        ctk.CTkLabel(frame_bg, text="Redacta el contenido paso a paso y añade capturas o imágenes explicativas.", font=("Segoe UI", 12), text_color="#A0A0B0").pack(pady=(0, 15))

        frame_inputs = ctk.CTkFrame(frame_bg, fg_color="transparent")
        frame_inputs.pack(fill="x", padx=20, pady=5)

        ctk.CTkLabel(frame_inputs, text="Título de la Clase:", font=("Segoe UI", 12, "bold"), text_color="#E5E7EB").pack(anchor="w", pady=(0, 2))
        entry_titulo = ctk.CTkEntry(frame_inputs, placeholder_text="Ej: Tutorial paso a paso de Tablas en Word", width=570, height=38, fg_color="#1E1E2E")
        entry_titulo.pack(anchor="w", pady=(0, 10))

        ctk.CTkLabel(frame_inputs, text="Módulo o Tema:", font=("Segoe UI", 12, "bold"), text_color="#E5E7EB").pack(anchor="w", pady=(0, 2))
        entry_tema = ctk.CTkEntry(frame_inputs, placeholder_text="Ej: Word / Excel / PowerPoint", width=570, height=38, fg_color="#1E1E2E")
        entry_tema.pack(anchor="w", pady=(0, 10))

        ctk.CTkLabel(frame_inputs, text="Contenido y Explicación:", font=("Segoe UI", 12, "bold"), text_color="#E5E7EB").pack(anchor="w", pady=(0, 2))
        texto_contenido = ctk.CTkTextbox(frame_inputs, width=570, height=200, fg_color="#1E1E2E", font=("Segoe UI", 12))
        texto_contenido.pack(anchor="w", pady=(0, 10))

        frame_imagen = ctk.CTkFrame(frame_bg, fg_color="#1E1E2E", corner_radius=8)
        frame_imagen.pack(fill="x", padx=20, pady=10)

        lbl_estado_img = ctk.CTkLabel(frame_imagen, text="📷 Ninguna imagen seleccionada", font=("Segoe UI", 11), text_color="#9CA3AF")
        lbl_estado_img.pack(side="left", padx=15, pady=12)

        def seleccionar_imagen():
            archivo = filedialog.askopenfilename(
                title="Seleccionar Captura o Imagen",
                filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.webp")]
            )
            if archivo:
                self.ruta_imagen_seleccionada = archivo
                nombre_corto = archivo.split("/")[-1].split("\\")[-1]
                lbl_estado_img.configure(text=f"🖼️ Imagen: {nombre_corto}", text_color="#10B981")

        ctk.CTkButton(
            frame_imagen, text="📁 Subir Foto / Captura", font=("Segoe UI", 11, "bold"),
            fg_color="#4B5563", hover_color="#374151", width=150, height=32,
            command=seleccionar_imagen
        ).pack(side="right", padx=15, pady=10)

        def publicar_clase_manual():
            titulo = entry_titulo.get().strip()
            tema = entry_tema.get().strip()
            contenido = texto_contenido.get("1.0", "end").strip()

            if not titulo or not tema or not contenido:
                messagebox.showwarning("Campos Incompletos", "Por favor completa el título, el tema y el contenido.")
                return

            conexion = obtener_conexion()
            if conexion:
                try:
                    cursor = conexion.cursor()
                    sql = "INSERT INTO clases (titulo, tema, contenido_interactivo, creado_por) VALUES (%s, %s, %s, %s)"
                    
                    contenido_final = contenido
                    if self.ruta_imagen_seleccionada:
                        contenido_final += f"\n\n[Imagen adjunta: {self.ruta_imagen_seleccionada}]"

                    cursor.execute(sql, (titulo, tema, contenido_final, self.usuario_actual['nombre']))
                    conexion.commit()
                    cursor.close()
                    conexion.close()

                    registrar_auditoria(self.usuario_actual['nombre'], f"Publicó clase manual: {titulo}")
                    messagebox.showinfo("¡Éxito!", "📚 ¡La clase manual ha sido publicada con éxito!")
                    ventana_manual.destroy()
                except Exception as e:
                    messagebox.showerror("Error de Base de Datos", f"No se pudo guardar la clase: {e}")

        ctk.CTkButton(
            frame_bg, text="🚀 Publicar Clase Oficial", font=("Segoe UI", 14, "bold"),
            fg_color="#10B981", hover_color="#059669", width=250, height=45,
            command=publicar_clase_manual
        ).pack(pady=15)

    def abrir_gestionar_clases(self):
        v_ges = ctk.CTkToplevel(self)
        v_ges.title("Gestionar y Eliminar Clases Publicadas")
        v_ges.geometry("650x550")
        v_ges.grab_set()

        frame_bg = ctk.CTkFrame(v_ges, fg_color="#12121C")
        frame_bg.pack(fill="both", expand=True, padx=15, pady=15)

        ctk.CTkLabel(frame_bg, text="🗑️ Gestión de Clases Interactivas", font=("Segoe UI", 16, "bold"), text_color="#EF4444").pack(pady=(10, 5))
        ctk.CTkLabel(frame_bg, text="Aquí puedes visualizar todas las clases publicadas y eliminarlas si lo deseas.", font=("Segoe UI", 11), text_color="#9CA3AF").pack(pady=(0, 10))

        scroll_clases = ctk.CTkScrollableFrame(frame_bg, fg_color="transparent", width=580, height=400)
        scroll_clases.pack(fill="both", expand=True, padx=10, pady=10)

        def cargar_lista_clases():
            for w in scroll_clases.winfo_children():
                w.destroy()

            conexion = obtener_conexion()
            if conexion:
                try:
                    cursor = conexion.cursor(dictionary=True)
                    cursor.execute("SELECT id, titulo, tema, creado_por FROM clases ORDER BY id DESC")
                    clases = cursor.fetchall()
                    cursor.close()
                    conexion.close()

                    if not clases:
                        ctk.CTkLabel(scroll_clases, text="No hay clases publicadas actualmente.", font=("Segoe UI", 12), text_color="#64748B").pack(pady=20)
                        return

                    for c in clases:
                        card = ctk.CTkFrame(scroll_clases, fg_color="#1E1E2E", corner_radius=8)
                        card.pack(fill="x", pady=6, padx=5)

                        info_txt = f"[{c['tema'].upper()}] {c['titulo']} — Creado por: {c.get('creado_por', 'Admin')}"
                        ctk.CTkLabel(card, text=info_txt, font=("Segoe UI", 12, "bold"), text_color="#FFFFFF", wraplength=420, justify="left").pack(side="left", padx=15, pady=12)

                        def eliminar_clase(id_clase, titulo_clase):
                            if messagebox.askyesno("Confirmar Eliminación", f"¿Estás seguro de que deseas eliminar la clase:\n\n'{titulo_clase}'?"):
                                con_del = obtener_conexion()
                                if con_del:
                                    try:
                                        cur_del = con_del.cursor()
                                        cur_del.execute("DELETE FROM clases WHERE id = %s", (id_clase,))
                                        con_del.commit()
                                        cur_del.close()
                                        con_del.close()
                                        
                                        registrar_auditoria(self.usuario_actual['nombre'], f"Eliminó la clase ID #{id_clase}")
                                        messagebox.showinfo("Eliminado", "La clase ha sido eliminada con éxito.")
                                        cargar_lista_clases()
                                    except Exception as e:
                                        messagebox.showerror("Error", f"No se pudo eliminar la clase: {e}")

                        ctk.CTkButton(
                            card, text="🗑️ Eliminar", font=("Segoe UI", 11, "bold"),
                            fg_color="#EF4444", hover_color="#DC2626", width=100, height=32,
                            command=lambda cid=c['id'], ctit=c['titulo']: eliminar_clase(cid, ctit)
                        ).pack(side="right", padx=15, pady=10)

                except Exception as e:
                    print(f"Error al listar clases para gestión: {e}")

        cargar_lista_clases()

    def _obtener_carpeta_videos(self):
        import os
        base_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
        carpeta_videos = os.path.join(base_dir, "videos_ofimatica")
        for cat in ("Word", "Excel", "PowerPoint"):
            os.makedirs(os.path.join(carpeta_videos, cat), exist_ok=True)
        return carpeta_videos

    def _cargar_catalogo_videos(self, categoria=None):
        conexion = obtener_conexion()
        if not conexion:
            return []
        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            if categoria and categoria != "Todos":
                sql = """
                    SELECT id, titulo, categoria, archivo, creado_por, usuario_id, fecha_hora
                    FROM videos_clases
                    WHERE categoria = %s
                    ORDER BY id DESC
                """
                cursor.execute(sql, (categoria,))
            else:
                sql = """
                    SELECT id, titulo, categoria, archivo, creado_por, usuario_id, fecha_hora
                    FROM videos_clases
                    ORDER BY id DESC
                """
                cursor.execute(sql)
            return cursor.fetchall()
        except Exception as e:
            print(f"Error al consultar videos_clases: {e}")
            return []
        finally:
            if cursor:
                cursor.close()
            conexion.close()

    def abrir_gestionar_videos_admin(self):
        """Permite al Administrador (o SU) subir y quitar videos en Word, Excel y PowerPoint"""
        import os
        import shutil
        import datetime

        carpeta_videos = self._obtener_carpeta_videos()
        ruta_video_origen = {"valor": None}

        ventana_vid = ctk.CTkToplevel(self)
        ventana_vid.title("Gestión de Videos de Clases y Lecciones")
        ventana_vid.geometry("720x680")
        ventana_vid.resizable(False, False)
        ventana_vid.grab_set()

        frame_bg = ctk.CTkFrame(ventana_vid, fg_color="#12121C")
        frame_bg.pack(fill="both", expand=True, padx=15, pady=15)

        ctk.CTkLabel(
            frame_bg,
            text="🎬 Gestión de Videos (Word, Excel y PowerPoint)",
            font=("Segoe UI", 17, "bold"),
            text_color="#60A5FA"
        ).pack(pady=(12, 8))

        card_subir = ctk.CTkFrame(frame_bg, fg_color="#1E1E2E", corner_radius=12)
        card_subir.pack(fill="x", padx=15, pady=(0, 12))

        fila_1 = ctk.CTkFrame(card_subir, fg_color="transparent")
        fila_1.pack(fill="x", padx=15, pady=(12, 6))

        entry_titulo_vid = ctk.CTkEntry(
            fila_1,
            placeholder_text="Título del video o lección (ej. Tablas dinámicas en Excel)",
            width=430,
            height=35,
            fg_color="#12121C"
        )
        entry_titulo_vid.pack(side="left", padx=(0, 10))

        combo_cat_vid = ctk.CTkComboBox(
            fila_1,
            values=["Word", "Excel", "PowerPoint"],
            width=190,
            height=35,
            state="readonly"
        )
        combo_cat_vid.pack(side="right")
        combo_cat_vid.set("Word")

        fila_2 = ctk.CTkFrame(card_subir, fg_color="transparent")
        fila_2.pack(fill="x", padx=15, pady=(4, 12))

        lbl_archivo_vid = ctk.CTkLabel(
            fila_2,
            text="Ningún archivo de video seleccionado",
            font=("Segoe UI", 11),
            text_color="#9CA3AF"
        )
        lbl_archivo_vid.pack(side="left")

        def seleccionar_archivo_video():
            archivo = filedialog.askopenfilename(
                title="Seleccionar Video de Clase",
                filetypes=[("Videos", "*.mp4 *.mkv *.avi *.mov *.webm")]
            )
            if archivo:
                ruta_video_origen["valor"] = archivo
                lbl_archivo_vid.configure(
                    text=f"🎥 {os.path.basename(archivo)}",
                    text_color="#10B981"
                )

        ctk.CTkButton(
            fila_2,
            text="📁 Elegir Video",
            font=("Segoe UI", 11, "bold"),
            fg_color="#374151",
            hover_color="#4B5563",
            width=120,
            height=32,
            command=seleccionar_archivo_video
        ).pack(side="right", padx=(8, 0))

        header_lista = ctk.CTkFrame(frame_bg, fg_color="transparent")
        header_lista.pack(fill="x", padx=15, pady=(2, 6))

        ctk.CTkLabel(
            header_lista,
            text="Videos Publicados",
            font=("Segoe UI", 14, "bold"),
            text_color="#F5F5F7"
        ).pack(side="left")

        combo_filtro_admin = ctk.CTkComboBox(
            header_lista,
            values=["Todos", "Word", "Excel", "PowerPoint"],
            width=160,
            height=30,
            state="readonly",
            command=lambda _: refrescar_lista_videos_admin()
        )
        combo_filtro_admin.pack(side="right")
        combo_filtro_admin.set("Todos")

        scroll_videos = ctk.CTkScrollableFrame(frame_bg, fg_color="#1E1E2E", corner_radius=12, height=290)
        scroll_videos.pack(fill="both", expand=True, padx=15, pady=(0, 10))

        def refrescar_lista_videos_admin():
            for w in scroll_videos.winfo_children():
                w.destroy()

            cat_filtro = combo_filtro_admin.get()
            videos = self._cargar_catalogo_videos(cat_filtro)

            if not videos:
                ctk.CTkLabel(
                    scroll_videos,
                    text="No hay videos registrados en esta categoría.",
                    font=("Segoe UI", 12),
                    text_color="#9CA3AF"
                ).pack(pady=25)
                return

            for v in videos:
                fila = ctk.CTkFrame(scroll_videos, fg_color="#12121C", corner_radius=8)
                fila.pack(fill="x", pady=5, padx=6)

                info = (
                    f"[{v.get('categoria', 'General')}] {v.get('titulo', 'Sin título')}\n"
                    f"Archivo: {v.get('archivo', '')}  |  Subido por: {v.get('creado_por', 'Admin')}"
                )
                ctk.CTkLabel(
                    fila,
                    text=info,
                    font=("Segoe UI", 11, "bold"),
                    text_color="#E5E7EB",
                    justify="left"
                ).pack(side="left", padx=12, pady=8)

                def quitar_video(video_row=v):
                    if not messagebox.askyesno("Confirmar", "¿Deseas quitar este video del sistema?"):
                        return

                    vid_id = video_row.get("id")
                    cat_v = video_row.get("categoria", "Word")
                    nom_arch = video_row.get("archivo", "")
                    tit_v = video_row.get("titulo", "")

                    conexion = obtener_conexion()
                    if not conexion:
                        messagebox.showerror("Error de Conexión", "No se pudo conectar con MySQL.")
                        return

                    cursor = None
                    try:
                        cursor = conexion.cursor()
                        cursor.execute("DELETE FROM videos_clases WHERE id = %s", (vid_id,))
                        conexion.commit()

                        ruta_local = os.path.join(carpeta_videos, cat_v, nom_arch)
                        if nom_arch and os.path.exists(ruta_local):
                            try:
                                os.remove(ruta_local)
                            except Exception as e_file:
                                print(f"Aviso al borrar archivo local: {e_file}")

                        if self.usuario_actual:
                            registrar_auditoria(
                                self.usuario_actual.get("nombre", "Admin"),
                                f"Quitó el video '{tit_v}' ({cat_v}, ID {vid_id})"
                            )
                        refrescar_lista_videos_admin()
                    except Exception as e:
                        messagebox.showerror("Error al Quitar", f"No se pudo eliminar el registro: {e}")
                    finally:
                        if cursor:
                            cursor.close()
                        conexion.close()

                ctk.CTkButton(
                    fila,
                    text="🗑️ Quitar",
                    font=("Segoe UI", 11, "bold"),
                    fg_color="#EF4444",
                    hover_color="#DC2626",
                    width=95,
                    height=30,
                    command=quitar_video
                ).pack(side="right", padx=12, pady=8)

        def subir_video():
            titulo = entry_titulo_vid.get().strip()
            categoria = combo_cat_vid.get().strip()
            origen = ruta_video_origen["valor"]

            if not titulo or not origen:
                messagebox.showwarning("Datos Incompletos", "Ingresa un título y selecciona un archivo de video.")
                return

            if not os.path.exists(origen):
                messagebox.showerror("Error", "El archivo de video seleccionado no existe.")
                return

            conexion = obtener_conexion()
            if not conexion:
                messagebox.showerror("Error de Conexión", "No se pudo conectar con MySQL.")
                return

            ext = os.path.splitext(origen)[1].lower()
            sello = datetime.datetime.now().strftime("%Y%m%d%H%M%S%f")
            nombre_guardado = f"{categoria.lower()}_{sello}{ext}"
            destino = os.path.join(carpeta_videos, categoria, nombre_guardado)

            cursor = None
            try:
                shutil.copy2(origen, destino)
                autor = self.usuario_actual.get("nombre", "Administrador") if self.usuario_actual else "Administrador"
                autor_id = self.usuario_actual.get("id") if self.usuario_actual else None

                cursor = conexion.cursor()
                sql = """
                    INSERT INTO videos_clases (titulo, categoria, archivo, creado_por, usuario_id)
                    VALUES (%s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (titulo, categoria, nombre_guardado, autor, autor_id))
                conexion.commit()

                registrar_auditoria(
                    autor,
                    f"Subió video '{titulo}' en la categoría {categoria}"
                )

                entry_titulo_vid.delete(0, "end")
                ruta_video_origen["valor"] = None
                lbl_archivo_vid.configure(text="Ningún archivo de video seleccionado", text_color="#9CA3AF")
                messagebox.showinfo("¡Éxito!", f"Video registrado en {categoria}.")
                refrescar_lista_videos_admin()
            except Exception as e:
                if os.path.exists(destino):
                    try:
                        os.remove(destino)
                    except Exception:
                        pass
                messagebox.showerror("Error al Subir", f"No se pudo guardar el video: {e}")
            finally:
                if cursor:
                    cursor.close()
                conexion.close()

        ctk.CTkButton(
            fila_2,
            text="⬆️ Subir Video",
            font=("Segoe UI", 11, "bold"),
            fg_color="#10B981",
            hover_color="#059669",
            width=120,
            height=32,
            command=subir_video
        ).pack(side="right")

        refrescar_lista_videos_admin()

    def abrir_seccion_videos_estudiante(self):
        """Sección para que los estudiantes vean videos divididos en Word, Excel y PowerPoint"""
        import os
        carpeta_videos = self._obtener_carpeta_videos()

        ventana_est_vid = ctk.CTkToplevel(self)
        ventana_est_vid.title("Videoteca de Clases - Word, Excel y PowerPoint")
        ventana_est_vid.geometry("700x560")
        ventana_est_vid.resizable(False, False)
        ventana_est_vid.grab_set()

        frame_bg = ctk.CTkFrame(ventana_est_vid, fg_color="#12121C")
        frame_bg.pack(fill="both", expand=True, padx=15, pady=15)

        ctk.CTkLabel(
            frame_bg,
            text="🎓 Videoteca de Clases y Lecciones",
            font=("Segoe UI", 18, "bold"),
            text_color="#60A5FA"
        ).pack(pady=(12, 4))

        ctk.CTkLabel(
            frame_bg,
            text="Selecciona una categoría para ver los videos disponibles.",
            font=("Segoe UI", 12),
            text_color="#9CA3AF"
        ).pack(pady=(0, 10))

        tabview = ctk.CTkTabview(
            frame_bg,
            fg_color="#1E1E2E",
            segmented_button_fg_color="#12121C",
            segmented_button_selected_color="#3B82F6"
        )
        tabview.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        categorias = ["Word", "Excel", "PowerPoint"]
        todos_videos = self._cargar_catalogo_videos()

        for cat in categorias:
            tab = tabview.add(f"📹 {cat}")
            scroll_cat = ctk.CTkScrollableFrame(tab, fg_color="#12121C", corner_radius=10)
            scroll_cat.pack(fill="both", expand=True, padx=6, pady=6)

            vids_cat = [v for v in todos_videos if v.get("categoria") == cat]
            if not vids_cat:
                ctk.CTkLabel(
                    scroll_cat,
                    text=f"Aún no hay videos publicados en {cat}.",
                    font=("Segoe UI", 12),
                    text_color="#9CA3AF"
                ).pack(pady=30)
                continue

            for v in vids_cat:
                card = ctk.CTkFrame(scroll_cat, fg_color="#1E1E2E", corner_radius=8)
                card.pack(fill="x", pady=6, padx=6)

                fecha_txt = str(v.get("fecha_hora", ""))
                desc = f"🎬 {v.get('titulo', 'Lección')}\nPublicado: {fecha_txt}"
                ctk.CTkLabel(
                    card,
                    text=desc,
                    font=("Segoe UI", 12, "bold"),
                    text_color="#FFFFFF",
                    justify="left"
                ).pack(side="left", padx=14, pady=10)

                def reproducir_video(video_obj=v, categoria_actual=cat):
                    ruta_archivo = os.path.join(
                        carpeta_videos,
                        video_obj.get("categoria", categoria_actual),
                        video_obj.get("archivo", "")
                    )
                    if not os.path.exists(ruta_archivo):
                        messagebox.showerror("Archivo no encontrado", "El archivo de video no está disponible en el equipo.")
                        return
                    try:
                        if os.name == "nt":
                            os.startfile(ruta_archivo)
                        else:
                            import subprocess
                            subprocess.Popen(["xdg-open", ruta_archivo])

                        if self.usuario_actual:
                            registrar_auditoria(
                                self.usuario_actual.get("nombre", "Estudiante"),
                                f"Vio el video '{video_obj.get('titulo')}' ({video_obj.get('categoria')})"
                            )
                    except Exception as e:
                        messagebox.showerror("Error al reproducir", f"No se pudo abrir el video: {e}")

                ctk.CTkButton(
                    card,
                    text="▶️ Ver Video",
                    font=("Segoe UI", 12, "bold"),
                    fg_color="#10B981",
                    hover_color="#059669",
                    width=115,
                    height=34,
                    command=reproducir_video
                ).pack(side="right", padx=14, pady=10)

    

    # ....................
    # Nivel 1: Estudiante
    # ....................
    def mostrar_panel_estudiante(self):
        self.limpiar_pantalla()
        self.crear_encabezado("Panel de Aprendizaje y Práctica", f"Estudiante: {self.usuario_actual['nombre']}")

        # Se inicia el diccionario global de respuestas
        self.respuestas_estudiante_vars = {}

        # Barra de navegación superior para el estudiante
        f_nav_est = ctk.CTkFrame(self.contenedor_principal, fg_color="#1E1E2E", height=50)
        f_nav_est.pack(fill="x", padx=15, pady=(15, 5))

        # Contenedor dinámico principal
        self.frame_contenido_estudiante = ctk.CTkFrame(self.contenedor_principal, fg_color="transparent")
        self.frame_contenido_estudiante.pack(fill="both", expand=True, padx=15, pady=5)

        def cargar_seccion_clases():
            for w in self.frame_contenido_estudiante.winfo_children():
                w.destroy()

            scroll_clases = ctk.CTkScrollableFrame(self.frame_contenido_estudiante, fg_color="transparent")
            scroll_clases.pack(fill="both", expand=True)

            ctk.CTkLabel(scroll_clases, text="📚 Clases Interactivas Disponibles", font=("Segoe UI", 16, "bold"), text_color="#60A5FA").pack(anchor="w", padx=10, pady=10)
            ctk.CTkLabel(scroll_clases, text="Explora el material educativo interactivo generado para tu aprendizaje.", font=("Segoe UI", 12), text_color="#9CA3AF").pack(anchor="w", padx=10, pady=(0, 10))

            conexion = obtener_conexion()
            if conexion:
                try:
                    cursor = conexion.cursor(dictionary=True)
                    cursor.execute("SELECT id, titulo, tema, contenido_interactivo, fecha_creacion FROM clases ORDER BY id DESC")
                    clases = cursor.fetchall()
                    cursor.close()
                    conexion.close()

                    if not clases:
                        ctk.CTkLabel(scroll_clases, text="No hay clases interactivas publicadas todavía.", font=("Segoe UI", 12), text_color="#64748B").pack(pady=20)
                        return

                    for c in clases:
                        card_c = ctk.CTkFrame(scroll_clases, fg_color="#12121C", corner_radius=10)
                        card_c.pack(fill="x", pady=8, padx=5)

                        ctk.CTkLabel(card_c, text=c['titulo'], font=("Segoe UI", 14, "bold"), text_color="#FFFFFF").pack(anchor="w", padx=15, pady=(10, 2))
                        ctk.CTkLabel(card_c, text=f"Tema: {c['tema']}  —  Publicado el: {c['fecha_creacion']}", font=("Segoe UI", 10), text_color="#94A3B8").pack(anchor="w", padx=15, pady=(0, 10))

                        def abrir_detalle_clase(contenido_texto, titulo_texto):
                            v_lec = ctk.CTkToplevel(self)
                            v_lec.title(titulo_texto)
                            v_lec.geometry("650x700")
                            v_lec.grab_set()

                            f_txt = ctk.CTkScrollableFrame(v_lec, fg_color="#0F172A")
                            f_txt.pack(fill="both", expand=True, padx=15, pady=15)

                            ctk.CTkLabel(f_txt, text=titulo_texto, font=("Segoe UI", 16, "bold"), text_color="#38BDF8").pack(pady=(5, 10))

                            # Extraer la ruta de la imagen si está adjunta en el texto
                            ruta_img = None
                            texto_limpio = contenido_texto
                            if "[Imagen adjunta:" in contenido_texto:
                                partes = contenido_texto.split("[Imagen adjunta:")
                                texto_limpio = partes[0].strip()
                                posible_ruta = partes[1].replace("]", "").strip()
                                import os
                                if os.path.exists(posible_ruta):
                                    ruta_img = posible_ruta

                            # Mostrar el texto de la clase limpio
                            ctk.CTkLabel(
                                f_txt, text=texto_limpio, font=("Segoe UI", 13),
                                text_color="#F8FAFC", justify="left", wraplength=580
                            ).pack(padx=10, pady=10, anchor="w")

                            # Si existe una imagen válida, cargarla y mostrarla visualmente en pantalla
                            if ruta_img:
                                try:
                                    from PIL import Image
                                    pil_img = Image.open(ruta_img)

                                    # Ajustar tamaño manteniendo la proporción (el ancho máximo 500px)
                                    ancho_max = 500
                                    w_percent = (ancho_max / float(pil_img.size[0]))
                                    h_size = int(float(pil_img.size[1]) * float(w_percent))

                                    img_redimensionada = pil_img.resize((ancho_max, h_size), Image.Resampling.LANCZOS)
                                    ctk_img = ctk.CTkImage(light_image=img_redimensionada, dark_image=img_redimensionada, size=(ancho_max, h_size))

                                    lbl_img = ctk.CTkLabel(f_txt, image=ctk_img, text="")
                                    lbl_img.image = ctk_img  # Referencia para evitar que Python la borre de memoria
                                    lbl_img.pack(pady=15, anchor="center")
                                except Exception as e:
                                    ctk.CTkLabel(f_txt, text=f"[No se pudo renderizar la imagen: {e}]", font=("Segoe UI", 11), text_color="#EF4444").pack(pady=5)

                        ctk.CTkButton(
                            card_c, text="📖 Leer Clase Interactiva", font=("Segoe UI", 12, "bold"),
                            fg_color="#6366F1", hover_color="#4F46E5", width=180, height=35,
                            command=lambda cont=c['contenido_interactivo'], tit=c['titulo']: abrir_detalle_clase(cont, tit)
                        ).pack(anchor="e", padx=15, pady=10)

                except Exception as e:
                    print(f"Error cargando clases: {e}")

        def cargar_seccion_ejercicios():
            for w in self.frame_contenido_estudiante.winfo_children():
                w.destroy()

            frame_pestanas_area = ctk.CTkFrame(self.frame_contenido_estudiante, fg_color="transparent")
            frame_pestanas_area.pack(fill="both", expand=True, padx=5, pady=5)

            frame_barra_inferior = ctk.CTkFrame(self.frame_contenido_estudiante, fg_color="#1E1E2E", height=60, corner_radius=12)
            frame_barra_inferior.pack(fill="x", padx=5, pady=(5, 5))
            frame_barra_inferior.pack_propagate(False)

            ctk.CTkButton(
                frame_barra_inferior, text="🚀 Enviar Todas las Prácticas",
                fg_color="#3B82F6", hover_color="#2563EB", width=260, height=40,
                font=("Segoe UI", 14, "bold"),
                command=self.procesar_envio_todas_las_practicas
            ).pack(side="right", padx=20, pady=10)

            ctk.CTkLabel(
                frame_barra_inferior, text="💡 Responde tus ejercicios en las pestañas y haz clic en enviar cuando termines.",
                font=("Segoe UI", 11), text_color="#9CA3AF"
            ).pack(side="left", padx=20)

            conexion = obtener_conexion()
            if conexion:
                try:
                    cursor = conexion.cursor(dictionary=True)
                    cursor.execute("SELECT COUNT(*) as total FROM ejercicios_practica")
                    if cursor.fetchone()['total'] == 0:
                        self.insertar_practicas_por_defecto(conexion)

                    cursor.execute("SELECT * FROM ejercicios_practica ORDER BY id ASC")
                    practicas_db = cursor.fetchall()

                    cursor.execute("SELECT practica_id FROM estudiante_practica_estado WHERE usuario_id = %s", (self.usuario_actual['id'],))
                    respondidas = {row['practica_id'] for row in cursor.fetchall()}
                    cursor.close()
                    conexion.close()

                    categorias = ["Word", "Excel", "PowerPoint", "Atajos de Teclado"]
                    tabview_modulos = ctk.CTkTabview(frame_pestanas_area, fg_color="#1E1E2E", segmented_button_fg_color="#12121C", segmented_button_selected_color="#3B82F6")
                    tabview_modulos.pack(fill="both", expand=True, padx=0, pady=0)

                    tabs = {}
                    scroll_tabs = {}
                    for cat in categorias:
                        tab_nodo = tabview_modulos.add(cat)
                        tabs[cat] = tab_nodo
                        s_frame = ctk.CTkScrollableFrame(tab_nodo, fg_color="transparent")
                        s_frame.pack(fill="both", expand=True, padx=5, pady=5)
                        scroll_tabs[cat] = s_frame

                    for i, ej in enumerate(practicas_db, 1):
                        modulo_ej = ej.get('modulo', 'Word')
                        if modulo_ej not in scroll_tabs:
                            modulo_ej = "Word"

                        target_scroll = scroll_tabs[modulo_ej]
                        ya_respondida = ej['id'] in respondidas
                        tipo = ej.get('tipo_ejercicio', 'seleccion')

                        card = ctk.CTkFrame(target_scroll, fg_color="#12121C", corner_radius=8)
                        card.pack(fill="x", pady=6, padx=5)

                        estado_txt = " (Completado y Bloqueado 🔒)" if ya_respondida else ""
                        color_txt = "#10B981" if ya_respondida else "#3B82F6"

                        ctk.CTkLabel(card, text=f"Práctica #{i} — Tipo: {tipo.upper()}{estado_txt}", font=("Segoe UI", 11, "bold"), text_color=color_txt).pack(anchor="w", padx=15, pady=(8, 2))
                        ctk.CTkLabel(card, text=ej['pregunta'], font=("Segoe UI", 12), text_color="#FFFFFF", wraplength=650, justify="left").pack(anchor="w", padx=15, pady=2)

                        var_respuesta = ctk.StringVar(value="")

                        self.respuestas_estudiante_vars[ej['id']] = {
                            "var": var_respuesta,
                            "tipo": tipo,
                            "correcta_sel": ej.get('respuesta_correcta'),
                            "correcta_vf": ej.get('respuesta_vf'),
                            "correcta_teclas": ej.get('combinacion_teclas'),
                            "modulo": modulo_ej,
                            "ya_respondida": ya_respondida
                        }

                        options_frame = ctk.CTkFrame(card, fg_color="transparent")
                        options_frame.pack(anchor="w", padx=15, pady=5)

                        if tipo == 'seleccion':
                            opciones = {"A": ej.get('op_a'), "B": ej.get('op_b'), "C": ej.get('op_c'), "D": ej.get('op_d')}
                            for letra, texto_opcion in opciones.items():
                                if texto_opcion:
                                    lbl_opcion = f"{letra}) {texto_opcion}"
                                    rb = ctk.CTkRadioButton(options_frame, text=lbl_opcion, variable=var_respuesta, value=letra, font=("Segoe UI", 11), text_color="#E5E7EB")
                                    rb.pack(anchor="w", pady=2)
                                    if ya_respondida:
                                        rb.configure(state="disabled")

                        elif tipo == 'v_f':
                            for val, etiqueta in [("V", "Verdadero"), ("F", "Falso")]:
                                rb = ctk.CTkRadioButton(options_frame, text=etiqueta, variable=var_respuesta, value=val, font=("Segoe UI", 11), text_color="#E5E7EB")
                                rb.pack(anchor="w", pady=2)
                                if ya_respondida:
                                    rb.configure(state="disabled")

                        elif tipo == 'teclas':
                            entry_tecla_capturada = ctk.CTkEntry(options_frame, placeholder_text="Haz clic aquí y presiona las teclas...", width=320, height=35, fg_color="#1E1E2E", text_color="#3B82F6")
                            entry_tecla_capturada.pack(anchor="w", pady=5)

                            def capturar_atajo(event, var_v=var_respuesta, entry=entry_tecla_capturada):
                                teclas_presionadas = []
                                if event.state & 0x0004:
                                    teclas_presionadas.append("ctrl")
                                if event.state & 0x0001:
                                    teclas_presionadas.append("shift")

                                keysym = event.keysym.lower()
                                if keysym not in ["control_l", "control_r", "shift_l", "shift_r", "alt_l", "alt_r"]:
                                    teclas_presionadas.append(keysym)

                                combinacion_str = "+".join(teclas_presionadas)
                                var_v.set(combinacion_str)
                                entry.delete(0, 'end')
                                entry.insert(0, f"Atajo detectado: {combinacion_str.upper()}")
                                return "break"

                            if not ya_respondida:
                                entry_tecla_capturada.bind("<KeyPress>", capturar_atajo)
                            else:
                                entry_tecla_capturada.configure(state="disabled")

                except Exception as e:
                    print(f"Error al cargar ejercicios: {e}")

        ctk.CTkButton(f_nav_est, text="📚 Sección de Clases", font=("Segoe UI", 13, "bold"), fg_color="#6366F1", hover_color="#4F46E5", width=180, height=35, command=cargar_seccion_clases).pack(side="left", padx=15, pady=8)
        ctk.CTkButton(f_nav_est, text="🎯 Sección de Ejercicios", font=("Segoe UI", 13, "bold"), fg_color="#10B981", hover_color="#059669", width=180, height=35, command=cargar_seccion_ejercicios).pack(side="left", padx=5, pady=8)
        ctk.CTkButton(f_nav_est, text="🎬 Videos", font=("Segoe UI", 13, "bold"), fg_color="#0EA5E9", hover_color="#0284C7", width=140, height=35, command=self.abrir_seccion_videos_estudiante).pack(side="left", padx=5, pady=8)

        cargar_seccion_clases()

    # ...........................................
    # Método de clases
    # ...........................................
    def procesar_envio_todas_las_practicas(self):
        """Valida que todas las preguntas estén respondidas, califica y guarda en bloque"""
        for practica_id, datos in self.respuestas_estudiante_vars.items():
            if not datos.get("ya_respondida", False):
                seleccion = datos['var'].get().strip()
                if not seleccion:
                    messagebox.showwarning(
                        "Preguntas Incompletas",
                        "⚠️ Debes responder todas las preguntas pendientes antes de enviar tus prácticas."
                    )
                    return

        conexion = obtener_conexion()
        if conexion:
            cursor = None
            try:
                cursor = conexion.cursor()
                puntajes_por_modulo = {}
                total_por_modulo = {}

                for practica_id, datos in self.respuestas_estudiante_vars.items():
                    if datos.get("ya_respondida", False):
                        continue

                    seleccion = datos['var'].get().strip().lower()
                    if not seleccion:
                        continue

                    modulo = datos['modulo']
                    if modulo not in puntajes_por_modulo:
                        puntajes_por_modulo[modulo] = 0
                        total_por_modulo[modulo] = 0

                    total_por_modulo[modulo] += 10
                    acerto = False

                    tipo = datos['tipo']
                    if tipo == 'seleccion':
                        correcta = str(datos.get('correcta_sel', '')).strip().lower()
                        if seleccion == correcta:
                            acerto = True
                    elif tipo == 'v_f':
                        correcta = str(datos.get('correcta_vf', '')).strip().lower()
                        if seleccion == correcta:
                            acerto = True
                    elif tipo == 'teclas':
                        correcta = str(datos.get('correcta_teclas', '')).strip().lower()
                        if seleccion == correcta:
                            acerto = True

                    if acerto:
                        puntajes_por_modulo[modulo] += 10

                    cursor.execute(
                        "INSERT IGNORE INTO estudiante_practica_estado (usuario_id, practica_id, estado) VALUES (%s, %s, 'completado')",
                        (self.usuario_actual['id'], practica_id)
                    )

                for modulo, puntaje in puntajes_por_modulo.items():
                    total = total_por_modulo[modulo]
                    sql_cal = "INSERT INTO calificaciones (usuario_id, modulo, puntaje, total_preguntas, fecha_hora, tipo_intento) VALUES (%s, %s, %s, %s, NOW(), 'practica')"
                    cursor.execute(sql_cal, (self.usuario_actual['id'], modulo, puntaje, total))

                conexion.commit()
                messagebox.showinfo("¡Éxito!", "🎉 ¡Prácticas enviadas y evaluadas correctamente!")
                self.mostrar_panel_estudiante()

            except Exception as e:
                messagebox.showerror("Error", f"Ocurrió un error al procesar el envío: {e}")
            finally:
                if cursor:
                    cursor.close()
                conexion.close()

if __name__ == "__main__":
    app = SoftwareOfimaticaApp()
    app.mainloop()