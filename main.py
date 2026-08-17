import sys
from datetime import datetime

from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QMessageBox,
    QListWidgetItem,
    QTableWidgetItem,
    QComboBox,
)
from PyQt5 import uic

from utilidades.gestor_archivos import GestorArchivos
from utilidades.validaciones import Validador
from utilidades.excepciones import SistemaAcademicoError, DatoDuplicadoError, ValidacionError
from logica.estudiante import Estudiante
from logica.curso import Curso
from logica.calificacion import Calificacion
from logica.asistencia import Asistencia


class VentanaPrincipal(QMainWindow):
    CARRERAS = [
        "Computación e Informática",
        "Ingeniería de Software",
        "Redes y Comunicaciones",
        "Diseño Gráfico",
        "Administración de Empresas",
    ]
    TIPOS_EVALUACION = ["Examen Parcial", "Examen Final", "Práctica Calificada"]
    TIPOS_REPORTE = ["Consolidado de Promedios", "Asistencia", "Rendimiento General"]

    def __init__(self):
        super().__init__()
        uic.loadUi("gui/interfaz.ui", self)
        self.setWindowTitle("Sistema de Gestión Académica")
        self.gestor = GestorArchivos("base_datos")
        self._reporte_actual = None
        self._cargar_combos_fijos()
        self._conectar_eventos()
        self._cargar_cursos()
        self._cargar_combos_dinamicos()
        self._cargar_tabla_calificaciones()
        self._cargar_tabla_asistencia()

    def _cargar_combos_fijos(self):
        self.combo_estudiante_carrera.addItems(self.CARRERAS)
        self.combo_nota_tipo.addItems(self.TIPOS_EVALUACION)
        self.combo_reporte_tipo.addItems(self.TIPOS_REPORTE)

    def _conectar_eventos(self):
        self.btn_actualizar_cursos.clicked.connect(self._cargar_cursos)
        self.btn_guardar_estudiante.clicked.connect(self._guardar_estudiante)
        self.btn_limpiar_estudiante.clicked.connect(self._limpiar_estudiante)
        self.btn_guardar_nota.clicked.connect(self._guardar_nota)
        self.btn_guardar_asistencia.clicked.connect(self._guardar_asistencia)
        self.btn_generar_reporte.clicked.connect(self._generar_reporte)
        self.btn_exportar_txt.clicked.connect(self._exportar_reporte)

    def _cargar_cursos(self):
        self.lista_cursos.clear()
        try:
            registros = self.gestor.leer_json("cursos.json")
        except SistemaAcademicoError as error:
            QMessageBox.critical(self, "Error", error.mensaje)
            return
        for registro in registros:
            curso = Curso.desde_diccionario(registro)
            item = QListWidgetItem(str(curso))
            item.setToolTip(curso.nombre)
            self.lista_cursos.addItem(item)

    def _guardar_estudiante(self):
        try:
            codigo = Validador.validar_codigo("Código", self.txt_estudiante_codigo.text())
            nombre = Validador.validar_nombre(self.txt_estudiante_nombre.text())
            correo = Validador.validar_correo(self.txt_estudiante_correo.text())
            carrera = self.combo_estudiante_carrera.currentText()

            estudiantes = self.gestor.leer_json("estudiantes.json")
            if any(e["codigo"] == codigo for e in estudiantes):
                raise DatoDuplicadoError(codigo)

            estudiante = Estudiante(codigo, nombre, correo, carrera)
            self.gestor.agregar_registro("estudiantes.json", estudiante.a_diccionario())
        except SistemaAcademicoError as error:
            QMessageBox.warning(self, "Aviso", error.mensaje)
            return

        QMessageBox.information(self, "Éxito", "Estudiante registrado correctamente.")
        self._limpiar_estudiante()
        self._cargar_combos_dinamicos()

    def _limpiar_estudiante(self):
        self.txt_estudiante_codigo.clear()
        self.txt_estudiante_nombre.clear()
        self.txt_estudiante_correo.clear()
        self.combo_estudiante_carrera.setCurrentIndex(0)

    def _cargar_combos_dinamicos(self):
        try:
            estudiantes = self.gestor.leer_json("estudiantes.json")
            cursos = self.gestor.leer_json("cursos.json")
        except SistemaAcademicoError as error:
            QMessageBox.critical(self, "Error", error.mensaje)
            return

        self.combo_nota_estudiante.clear()
        for registro in estudiantes:
            estudiante = Estudiante.desde_diccionario(registro)
            self.combo_nota_estudiante.addItem(str(estudiante), estudiante.codigo)

        self.combo_nota_curso.clear()
        self.combo_asistencia_curso.clear()
        self.combo_reporte_curso.clear()
        self.combo_reporte_curso.addItem("Todos los cursos", None)
        for registro in cursos:
            curso = Curso.desde_diccionario(registro)
            self.combo_nota_curso.addItem(str(curso), curso.codigo)
            self.combo_asistencia_curso.addItem(str(curso), curso.codigo)
            self.combo_reporte_curso.addItem(str(curso), curso.codigo)

    def _cargar_tabla_calificaciones(self):
        try:
            registros = self.gestor.leer_json("calificaciones.json")
            estudiantes = self.gestor.leer_json("estudiantes.json")
            cursos = self.gestor.leer_json("cursos.json")
        except SistemaAcademicoError as error:
            QMessageBox.critical(self, "Error", error.mensaje)
            return

        nombres_est = {e["codigo"]: e["nombre"] for e in estudiantes}
        nombres_cur = {c["codigo"]: (c.get("nombre_corto") or c["nombre"]) for c in cursos}

        self.tabla_calificaciones.setRowCount(0)
        for registro in registros:
            calificacion = Calificacion.desde_diccionario(registro)
            fila = self.tabla_calificaciones.rowCount()
            self.tabla_calificaciones.insertRow(fila)
            valores = [
                nombres_est.get(calificacion.codigo_estudiante, calificacion.codigo_estudiante),
                nombres_cur.get(calificacion.codigo_curso, calificacion.codigo_curso),
                calificacion.tipo,
                str(calificacion.nota),
                calificacion.estado(),
            ]
            for columna, valor in enumerate(valores):
                self.tabla_calificaciones.setItem(fila, columna, QTableWidgetItem(valor))

    def _guardar_nota(self):
        try:
            codigo_estudiante = self.combo_nota_estudiante.currentData()
            codigo_curso = self.combo_nota_curso.currentData()
            if codigo_estudiante is None or codigo_curso is None:
                raise ValidacionError("registro", "Debe seleccionar estudiante y curso.")
            tipo = self.combo_nota_tipo.currentText()
            nota = Validador.validar_nota(self.spin_nota_valor.value())

            calificacion = Calificacion(codigo_estudiante, codigo_curso, tipo, nota)
            self.gestor.agregar_registro("calificaciones.json", calificacion.a_diccionario())
        except SistemaAcademicoError as error:
            QMessageBox.warning(self, "Aviso", error.mensaje)
            return

        QMessageBox.information(self, "Éxito", "Calificación registrada correctamente.")
        self._cargar_tabla_calificaciones()

    def _cargar_tabla_asistencia(self):
        try:
            estudiantes = self.gestor.leer_json("estudiantes.json")
        except SistemaAcademicoError as error:
            QMessageBox.critical(self, "Error", error.mensaje)
            return

        self.tabla_asistencia.setRowCount(0)
        for registro in estudiantes:
            estudiante = Estudiante.desde_diccionario(registro)
            fila = self.tabla_asistencia.rowCount()
            self.tabla_asistencia.insertRow(fila)
            self.tabla_asistencia.setItem(fila, 0, QTableWidgetItem(estudiante.codigo))
            self.tabla_asistencia.setItem(fila, 1, QTableWidgetItem(estudiante.nombre))
            combo = QComboBox()
            combo.addItems(list(Asistencia.ESTADOS_VALIDOS))
            self.tabla_asistencia.setCellWidget(fila, 2, combo)

    def _guardar_asistencia(self):
        codigo_curso = self.combo_asistencia_curso.currentData()
        if codigo_curso is None:
            QMessageBox.warning(self, "Aviso", "Debe seleccionar un curso.")
            return
        fecha = self.calendar_asistencia.selectedDate().toString("yyyy-MM-dd")

        try:
            registros = self.gestor.leer_json("asistencias.json")
            registros = [
                r for r in registros
                if not (r["fecha"] == fecha and r["codigo_curso"] == codigo_curso)
            ]
            for fila in range(self.tabla_asistencia.rowCount()):
                codigo_estudiante = self.tabla_asistencia.item(fila, 0).text()
                estado = self.tabla_asistencia.cellWidget(fila, 2).currentText()
                asistencia = Asistencia(codigo_estudiante, codigo_curso, fecha, estado)
                registros.append(asistencia.a_diccionario())
            self.gestor.escribir_json("asistencias.json", registros)
        except SistemaAcademicoError as error:
            QMessageBox.warning(self, "Aviso", error.mensaje)
            return

        QMessageBox.information(self, "Éxito", f"Asistencia del {fecha} guardada.")

    def _cargar_datos_base(self):
        estudiantes = self.gestor.leer_json("estudiantes.json")
        cursos = self.gestor.leer_json("cursos.json")
        nombres_est = {e["codigo"]: e["nombre"] for e in estudiantes}
        nombres_cur = {c["codigo"]: (c.get("nombre_corto") or c["nombre"]) for c in cursos}
        return nombres_est, nombres_cur

    def _generar_reporte(self):
        tipo = self.combo_reporte_tipo.currentText()
        codigo_curso = self.combo_reporte_curso.currentData()
        try:
            if tipo == "Consolidado de Promedios":
                encabezados, filas = self._reporte_promedios(codigo_curso)
            elif tipo == "Asistencia":
                encabezados, filas = self._reporte_asistencia(codigo_curso)
            else:
                encabezados, filas = self._reporte_rendimiento(codigo_curso)
        except SistemaAcademicoError as error:
            QMessageBox.critical(self, "Error", error.mensaje)
            return

        self._mostrar_reporte(encabezados, filas)
        self._reporte_actual = (tipo, encabezados, filas)

    def _reporte_promedios(self, codigo_curso):
        nombres_est, nombres_cur = self._cargar_datos_base()
        registros = self.gestor.leer_json("calificaciones.json")
        grupos = {}
        for r in registros:
            if codigo_curso is not None and r["codigo_curso"] != codigo_curso:
                continue
            clave = (r["codigo_estudiante"], r["codigo_curso"])
            grupos.setdefault(clave, []).append(Calificacion.desde_diccionario(r))

        encabezados = ["Estudiante", "Curso", "Promedio", "Estado"]
        filas = []
        for (cod_est, cod_cur), lista in grupos.items():
            promedio = Calificacion.calcular_promedio(lista)
            estado = "Aprobado" if promedio >= Calificacion.NOTA_MINIMA_APROBATORIA else "Desaprobado"
            filas.append([
                nombres_est.get(cod_est, cod_est),
                nombres_cur.get(cod_cur, cod_cur),
                str(promedio),
                estado,
            ])
        return encabezados, filas

    def _reporte_asistencia(self, codigo_curso):
        nombres_est, nombres_cur = self._cargar_datos_base()
        registros = self.gestor.leer_json("asistencias.json")
        grupos = {}
        for r in registros:
            if codigo_curso is not None and r["codigo_curso"] != codigo_curso:
                continue
            clave = (r["codigo_estudiante"], r["codigo_curso"])
            grupos.setdefault(clave, []).append(Asistencia.desde_diccionario(r))

        encabezados = ["Estudiante", "Curso", "% Asistencia"]
        filas = []
        for (cod_est, cod_cur), lista in grupos.items():
            porcentaje = Asistencia.calcular_porcentaje(lista)
            filas.append([
                nombres_est.get(cod_est, cod_est),
                nombres_cur.get(cod_cur, cod_cur),
                f"{porcentaje} %",
            ])
        return encabezados, filas

    def _reporte_rendimiento(self, codigo_curso):
        nombres_est, nombres_cur = self._cargar_datos_base()
        calificaciones = self.gestor.leer_json("calificaciones.json")
        asistencias = self.gestor.leer_json("asistencias.json")

        notas = {}
        for r in calificaciones:
            if codigo_curso is not None and r["codigo_curso"] != codigo_curso:
                continue
            clave = (r["codigo_estudiante"], r["codigo_curso"])
            notas.setdefault(clave, []).append(Calificacion.desde_diccionario(r))

        presencias = {}
        for r in asistencias:
            if codigo_curso is not None and r["codigo_curso"] != codigo_curso:
                continue
            clave = (r["codigo_estudiante"], r["codigo_curso"])
            presencias.setdefault(clave, []).append(Asistencia.desde_diccionario(r))

        encabezados = ["Estudiante", "Curso", "Promedio", "% Asistencia", "Estado"]
        filas = []
        for clave in set(notas) | set(presencias):
            cod_est, cod_cur = clave
            promedio = Calificacion.calcular_promedio(notas.get(clave, []))
            porcentaje = Asistencia.calcular_porcentaje(presencias.get(clave, []))
            estado = "Aprobado" if promedio >= Calificacion.NOTA_MINIMA_APROBATORIA else "Desaprobado"
            filas.append([
                nombres_est.get(cod_est, cod_est),
                nombres_cur.get(cod_cur, cod_cur),
                str(promedio),
                f"{porcentaje} %",
                estado,
            ])
        return encabezados, filas

    def _mostrar_reporte(self, encabezados, filas):
        self.tabla_reporte.clear()
        self.tabla_reporte.setColumnCount(len(encabezados))
        self.tabla_reporte.setHorizontalHeaderLabels(encabezados)
        self.tabla_reporte.setRowCount(0)
        for fila_datos in filas:
            fila = self.tabla_reporte.rowCount()
            self.tabla_reporte.insertRow(fila)
            for columna, valor in enumerate(fila_datos):
                self.tabla_reporte.setItem(fila, columna, QTableWidgetItem(valor))

    def _exportar_reporte(self):
        if not self._reporte_actual:
            QMessageBox.warning(self, "Aviso", "Primero genere un reporte.")
            return

        tipo, encabezados, filas = self._reporte_actual
        contenido = self._formatear_reporte(tipo, encabezados, filas)
        try:
            self.gestor.exportar_texto("reportes.txt", contenido)
            if "Estado" in encabezados:
                aprobados = len(self.gestor.buscar_en_texto("reportes.txt", r"\bAprobado\b"))
                desaprobados = len(self.gestor.buscar_en_texto("reportes.txt", r"\bDesaprobado\b"))
                self.gestor.reemplazar_en_texto("reportes.txt", r"#APROBADOS#", str(aprobados))
                self.gestor.reemplazar_en_texto("reportes.txt", r"#DESAPROBADOS#", str(desaprobados))
        except SistemaAcademicoError as error:
            QMessageBox.critical(self, "Error", error.mensaje)
            return

        QMessageBox.information(self, "Éxito", "Reporte exportado a base_datos/reportes.txt")

    def _formatear_reporte(self, tipo, encabezados, filas):
        anchos = [len(str(h)) for h in encabezados]
        for fila in filas:
            for i, valor in enumerate(fila):
                anchos[i] = max(anchos[i], len(str(valor)))

        def formatear_fila(valores):
            return " | ".join(str(v).ljust(ancho) for v, ancho in zip(valores, anchos))

        separador = "-+-".join("-" * ancho for ancho in anchos)
        borde = "=" * len(separador)

        lineas = [
            borde,
            f"REPORTE: {tipo}",
            f"Fecha de generación: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            f"Total de registros: {len(filas)}",
            borde,
            formatear_fila(encabezados),
            separador,
        ]
        for fila in filas:
            lineas.append(formatear_fila(fila))

        if "Estado" in encabezados:
            lineas.append(separador)
            lineas.append("Resumen: #APROBADOS# aprobado(s) | #DESAPROBADOS# desaprobado(s)")

        return "\n".join(lineas) + "\n"

if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = VentanaPrincipal()
    ventana.show()
    sys.exit(app.exec_())