from PySide6 import QtWidgets, QtCore
import os 
import sys 
import sqlite3
from datetime import datetime, date
import json


# --------- Banco de Dados ----------

pasta_localData = QtCore.QStandardPaths.writableLocation(
    QtCore.QStandardPaths.StandardLocation.AppDataLocation
)

os.makedirs(pasta_localData, exist_ok=True)

conexao = sqlite3.connect(os.path.join(pasta_localData, "metas.db"))
cursor = conexao.cursor()

cursor.execute("PRAGMA foreign_keys = ON;")

cursor.execute("""
CREATE TABLE IF NOT EXISTS metas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    prazo DATE NOT NULL
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS rotinas(
   id INTEGER PRIMARY KEY AUTOINCREMENT,
   titulo TEXT NOT NULL
);
""")

conexao.commit()

# ---------- TELAS ----------

# ---------- Tela Inicial ----------

class tela_inicial(QtWidgets.QWidget):
    
    
    tema_alterado = QtCore.Signal(str)
    
    def __init__(self,stack):
        super().__init__()
        
        self.stack = stack
        
        self.layout = QtWidgets.QGridLayout(self)
        self.layout.setSpacing(0)
        self.layout.setContentsMargins(0,0,0,0)
        
        # ---------- Temas ----------
        
        self.temas = QtWidgets.QComboBox()
        self.temas.addItems(["dark", "light"])
        self.temas.setObjectName("temas")
        self.temas.setMinimumHeight(50)
        self.temas.setMinimumWidth(60)
        self.temas.currentTextChanged.connect(self.tema_alterado.emit)   
        self.layout.addWidget(self.temas, 0, 0)
        
        
        # ---------- Título ----------
        
        self.titulo = QtWidgets.QLabel("Aqui é onde tudo começa !!")
        self.titulo.setObjectName("titulo_inicial")
        self.titulo.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.titulo, 1, 1, 1 , 2)
        
        # --------- Botão ( Nova Lista) ----------
        
        self.btn_nova_lista = QtWidgets.QPushButton("Nova Lista")
        self.btn_nova_lista.setObjectName("btn_nova_lista")
        self.btn_nova_lista.clicked.connect(self.ir_para_criacao)
        self.layout.addWidget(self.btn_nova_lista, 2, 1, 1, 2) 
        
        # --------- Botão ( Ver Listas ) ----------
        
        self.btn_ver_lista = QtWidgets.QPushButton("Ver Listas")
        self.btn_ver_lista.setObjectName("btn_ver_lista")
        self.btn_ver_lista.clicked.connect(self.ir_para_lista)
        self.layout.addWidget(self.btn_ver_lista, 3, 1)
        
        # --------- Botão ( Importar Lista ) ----------
        
        self.btn_imp_lista = QtWidgets.QPushButton("Importar")
        self.btn_imp_lista.setObjectName("btn_imp_lista")
        self.btn_imp_lista.clicked.connect(self.importar)
        self.layout.addWidget(self.btn_imp_lista, 3, 2)
        
        # --------- Widget de Espaço ----------
        self.espaco = QtWidgets.QWidget()
        self.espaco.setObjectName("espaco")
        self.layout.addWidget(self.espaco, 4, 4)
        
    
    # ---------- Funções ----------
    
    # ---------- Trocar Tela ----------
    
    def ir_para_lista(self):
        self.stack.setCurrentIndex(1)
        
    def ir_para_criacao(self):
        self.stack.setCurrentIndex(3)
        
    # ---------- Importar listas ---------
    
    def importar(self):
        
        try:
            
            caminho, _ = QtWidgets.QFileDialog.getOpenFileName(
                self,
                "Pegar lista",
                "",
                "Arquivos JSON (*.json)"
            )
            
            if not caminho:
                return
            
            with open(caminho, "r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
                                
                if dados["tipo"] == "meta":
                
                    cursor.execute("SELECT COUNT(*) FROM metas WHERE titulo = ?", (dados["titulo"],))
                    
                    count = cursor.fetchone()[0]
                    
                    if count != 0:
                        QtWidgets.QMessageBox.critical(self, "Erro", "Não poder ter duas tabelas com mesmo titulo")
                        return
                    
                    cursor.execute("INSERT INTO metas (titulo, prazo) VALUES (?, ?);", (dados["titulo"], dados["prazo"],))
                    id_lista = cursor.lastrowid
                    
                    cursor.execute(f"""
                        CREATE TABLE IF NOT EXISTS lista_{id_lista} (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            meta TEXT NOT NULL,
                            id_lista INTEGER,
                            estado TEXT DEFAULT 'pendente',
                            FOREIGN KEY (id_lista) REFERENCES metas(id)
                        );
                    """)
                    
                    for meta in dados["metas"]:
                        cursor.execute(f"""
                            INSERT INTO lista_{id_lista} (meta, id_lista, estado) VALUES (?, ?, ?);
                        """, (meta["meta"], id_lista, meta["estado"]))
                    
                    conexao.commit()
            
                    QtWidgets.QMessageBox.information(self, "Sucesso", "Lista importada com sucesso!")
                
                
                
                elif dados["tipo"] == "rotina":
                    
                    cursor.execute("SELECT COUNT(*) FROM rotinas WHERE titulo = ?", (dados["titulo"],))                
                    count = cursor.fetchone()[0]
                                        
                    if count != 0:
                        QtWidgets.QMessageBox.critical(self, "Erro", "Não poder ter duas tabelas com mesmo titulo")
                        return
                    
                    cursor.execute("INSERT INTO rotinas (titulo) VALUES (?);", (dados["titulo"],))                    
                    id_rotina= cursor.lastrowid
                    
                    cursor.execute(f"""
                        CREATE TABLE IF NOT EXISTS lista_rotinas_{id_rotina} (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            id_rotina INTEGER,
                            segunda TEXT NULL,
                            terca TEXT NULL,
                            quarta TEXT NULL,
                            quinta TEXT NULL,
                            sexta TEXT NULL,
                            sabado TEXT NULL,
                            domingo TEXT NULL,
                            FOREIGN KEY (id_rotina) REFERENCES rotinas(id)
                        );
                    """)
                    
                    
                    for dia in dados["dias"]:
                        cursor.execute(f"""
                            INSERT INTO lista_rotinas_{id_rotina} (id_rotina, segunda, terca, quarta, quinta, sexta, sabado, domingo) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
                        """, (id_rotina, dia["segunda"], dia["terca"], dia["quarta"], dia["quinta"], dia["sexta"], dia["sabado"], dia["domingo"]))
                    
                    conexao.commit()
                    QtWidgets.QMessageBox.information(self, "Sucesso", "Rotina importada importada com sucesso!")
                    
                
                self.ir_para_lista()
                
        except (sqlite3.Error, KeyError, ValueError, json.JSONDecodeError, OSError) as e:
            conexao.rollback()
            QtWidgets.QMessageBox.critical(self, "Erro", f"Erro em importar: {e}")
            return
        
# ---------- Tela Lista ----------

class tela_lista(QtWidgets.QWidget):
    tema_alterado = QtCore.Signal(str)
    lista_atual = QtCore.Signal(int)
    rotina_atual = QtCore.Signal(int)
    
    def __init__(self, stack):
        super().__init__()
        
        self.stack = stack
        self.stack.currentChanged.connect(self.mostrar_lista_metas)
                    
        self.layout = QtWidgets.QGridLayout(self)
        self.layout.setSpacing(0)
        self.layout.setContentsMargins(0,0,0,0)
        
        # ---------- Título ----------
        
        self.titulo = QtWidgets.QLabel("Todas as suas Metas !!")
        self.titulo.setObjectName("titulo_lista")
        self.titulo.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.titulo, 1, 1, 1, 2)
        
        # --------- Botão ( Voltar ) ----------
        
        self.btn_voltar = QtWidgets.QPushButton("Voltar")
        self.btn_voltar.setObjectName("btn_voltar")
        self.btn_voltar.clicked.connect(self.voltar_para_inicial)
        self.layout.addWidget(self.btn_voltar, 0, 3)
        
        # --------- Temas ----------
        
        self.temas = QtWidgets.QComboBox()
        self.temas.addItems(["dark", "light"])
        self.temas.setObjectName("temas")
        self.temas.setMinimumHeight(50)
        self.temas.setMinimumWidth(60)
        self.temas.currentTextChanged.connect(self.tema_alterado.emit)
        self.layout.addWidget(self.temas, 0, 0)
        
        # --------- Scroll das listas --------------
        
        self.scroll_lista = QtWidgets.QScrollArea()
        self.scroll_lista.setObjectName("scroll_lista")
        self.scroll_lista.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_lista.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll_lista.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        self.scroll_lista.setMinimumHeight(300)
        self.scroll_lista.setWidgetResizable(True)
        self.layout.addWidget(self.scroll_lista, 2, 0, 5, 4)
                
        # --------- Frame ( Lista de Metas ) ----------
        
        self.frame_listas = QtWidgets.QFrame()
        self.frame_listas.setObjectName("frame_listas")
        self.scroll_lista.setWidget(self.frame_listas)
        
        self.layout_listas = QtWidgets.QVBoxLayout(self.frame_listas)
        self.layout_listas.setAlignment(QtCore.Qt.AlignmentFlag.AlignHCenter)
        
        # ---------- Chamada da função ----------
        
        self.mostrar_lista_metas()
        

    # ---------- Funções ----------
    
    # ---------- Trocar Tela ----------

    def ir_para_metas(self, id_lista):
        self.lista_atual.emit(id_lista)
        self.stack.setCurrentIndex(2)
       
    def ir_para_rotinas(self, id_rotina):
        self.rotina_atual.emit(id_rotina)
        self.stack.setCurrentIndex(4)
    
    def voltar_para_inicial(self):
        self.stack.setCurrentIndex(0)
    
    # ---------- Limpar Layout ----------
    
    def limpar_layout(self,layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
            elif item.layout() is not None:
                self.limpar_layout(item.layout())
        
    # ---------- Mostrar Lista de Metas ----------
    
    def mostrar_lista_metas(self):
        
        self.limpar_layout(self.layout_listas)
        
        try:
            
            cursor.execute("SELECT titulo, id FROM metas;")

            nomes_id_listas = cursor.fetchall()
                        
            if not nomes_id_listas and self.layout_listas.count() == 0:
                
                self.sem_metas = QtWidgets.QLabel("Nenhuma meta cadastrada.")
                self.sem_metas.setObjectName("sem_metas")
                self.layout_listas.addWidget(self.sem_metas, alignment=QtCore.Qt.AlignmentFlag.AlignCenter | QtCore.Qt.AlignmentFlag.AlignTop)
            
            for lista in nomes_id_listas:
                nome_lista = lista[0]
                id_lista = lista[1]

                # --------- Frame ( Metas ) ----------
                        
                self.frame_metas = QtWidgets.QFrame()
                self.frame_metas.setObjectName("frame_metas")
                self.frame_metas.setMaximumHeight(70)
                self.frame_metas.setMaximumWidth(900)
                self.frame_metas.setSizePolicy(
                    QtWidgets.QSizePolicy.Policy.Expanding,
                    QtWidgets.QSizePolicy.Policy.Minimum,
                )
                self.layout_listas.addWidget(self.frame_metas)
            
                
                self.layout_metas = QtWidgets.QHBoxLayout(self.frame_metas)
                
                # ---------- Botão ( Meta ) ----------
                    
                self.btn_meta = QtWidgets.QPushButton(nome_lista)
                self.btn_meta.setObjectName("btn_meta")
                self.btn_meta.setMaximumHeight(50)
                self.btn_meta.clicked.connect(lambda checked = False, id_lista=id_lista: self.ir_para_metas(id_lista))
                
                self.layout_metas.addWidget(self.btn_meta)
                
                # ---------- Botão ( Editar o nome ) ----------
                
                self.btn_editar_nome = QtWidgets.QPushButton("Editar nome")
                self.btn_editar_nome.setObjectName("btn_editar_nome")
                self.btn_editar_nome.setMaximumHeight(30)
                self.btn_editar_nome.setMaximumWidth(60)
                self.btn_editar_nome.clicked.connect(lambda checked = False, id_lista=id_lista, tipo="meta": self.editar_nome_lista(id_lista,tipo))
                self.layout_metas.addWidget(self.btn_editar_nome)

                # ---------- Botão ( exportar ) ----------
                
                self.btn_exportar = QtWidgets.QPushButton("Exportar")
                self.btn_exportar.setObjectName("btn_exportar")
                self.btn_exportar.setMaximumHeight(30)
                self.btn_exportar.setMaximumWidth(60)
                self.btn_exportar.clicked.connect(lambda checked = False, id_lista= id_lista, tipo="meta": self.exportar(id_lista, tipo))
                self.layout_metas.addWidget(self.btn_exportar)
                                
                # ---------- Botão ( Deletar ) ----------
                
                self.btn_deletar = QtWidgets.QPushButton("X")
                self.btn_deletar.setObjectName("btn_deletar")
                self.btn_deletar.setMaximumWidth(30)
                self.btn_deletar.setMaximumHeight(30)
                self.btn_deletar.clicked.connect(lambda checked = False, id_lista=id_lista, tipo="meta": self.deletar_lista(id_lista, tipo))
                self.layout_metas.addWidget(self.btn_deletar)
            
                # ---------- Botão ( Ir para as rotinas ) ----------
                    
            self.btn_ir_rotinas = QtWidgets.QPushButton("Ir para as rotinas")
            self.btn_ir_rotinas.setObjectName("btn_ir_rotinas")
            self.btn_ir_rotinas.setMinimumHeight(40)
            self.btn_ir_rotinas.setMinimumWidth(200)
            self.btn_ir_rotinas.clicked.connect(self.mostrar_rotinas)
            self.layout_listas.addWidget(self.btn_ir_rotinas, alignment=QtCore.Qt.AlignmentFlag.AlignCenter | QtCore.Qt.AlignmentFlag.AlignBottom)  
            
        except sqlite3.Error as e:
            QtWidgets.QMessageBox.critical(self, "Erro", f"Erro ao buscar as metas: {e}")
            return
    
    # ---------- Deletar Lista ----------
    
    def deletar_lista(self, id_lista, tipo):
        
        valores_input = {
            "Não" : False,
            "Sim" : True
        }
        
        valor, verificacao = QtWidgets.QInputDialog.getItem(self,
            "Confirmação",
            "Quer mesmo excluir ?",
            list(valores_input.keys()),
            0,
            False)
        
        if not verificacao:
            return
        
        valor = valores_input[valor]

        if valor is False:
            return
        if valor is True:
            try:
                if tipo == "meta":
                    cursor.execute(f"DROP TABLE IF EXISTS lista_{id_lista};")
                    cursor.execute("DELETE FROM metas WHERE id = ?;", (id_lista,))
                    conexao.commit()
                    
                    self.mostrar_lista_metas()
                    QtWidgets.QMessageBox.information(self, "Sucesso", "Sucesso em apagar a lista")
                elif tipo == "rotina":
                    cursor.execute(f"DROP TABLE IF EXISTS lista_rotinas_{id_lista};")
                    cursor.execute("DELETE FROM rotinas WHERE id = ?;", (id_lista,))
                    conexao.commit()
                    
                    self.mostrar_rotinas()
                    QtWidgets.QMessageBox.information(self, "Sucesso", "Sucesso em apagar a rotina")
                else:
                    return
                
            except sqlite3.Error as e:
                QtWidgets.QMessageBox.critical(self, "Erro", f"Erro ao deletar a lista: {e}")
                return
        
    # ---------- Exportar -----------
    
    def exportar(self, id_lista, tipo):
        
        if tipo == "meta":
            try:
                
                cursor.execute("SELECT titulo, prazo FROM metas WHERE id = ?", (id_lista,))
                titulo, prazo = cursor.fetchone()
                
                cursor.execute(f"SELECT meta, estado FROM lista_{int(id_lista)}")
                metas = [{"meta": meta, "estado": estado} for meta, estado in cursor.fetchall()]
                
                dados = {
                    "tipo" : "meta",
                    "titulo": titulo,
                    "prazo": prazo,
                    "metas": metas,
                }
                
                caminho, _ = QtWidgets.QFileDialog.getSaveFileName(
                    self,
                    "Salvar lista",
                    "lista.json",
                    "Arquivos JSON (*.json)",
                )
                
                if not caminho:
                    return
                
                with open(caminho, "w", encoding="utf-8") as arquivo:
                    json.dump(dados, arquivo, ensure_ascii=False, indent=4)
                
                
            except sqlite3.Error as e:
                QtWidgets.QMessageBox.critical(self, "Erro", f"Erro para exportar a lista: {e}")
                return
        elif tipo == "rotina":
            try:
                cursor.execute("SELECT titulo FROM rotinas WHERE id = ?", (id_lista,))
                titulo = cursor.fetchone()[0]

                cursor.execute(f"SELECT segunda, terca, quarta, quinta, sexta, sabado, domingo FROM lista_rotinas_{int(id_lista)}")
                dias = [{"segunda" : segunda,
                         "terca": terca,
                         "quarta": quarta,
                         "quinta": quinta,
                         "sexta": sexta,
                         "sabado": sabado,
                         "domingo": domingo} for segunda, terca, quarta, quinta, sexta, sabado, domingo in cursor.fetchall()]

                dados = {
                    "tipo": "rotina",
                    "titulo": titulo,
                    "dias": dias
                }

                caminho, _ = QtWidgets.QFileDialog.getSaveFileName(
                    self,
                    "Salvar lista",
                    "rotina.json",
                    "Arquivos JSON (*.json)",
                )

                if not caminho:
                    return

                with open(caminho, "w", encoding="utf-8") as arquivo:
                    json.dump(dados, arquivo, ensure_ascii=False, indent=4)


            except sqlite3.Error as e:
                QtWidgets.QMessageBox.critical(self, "Erro", f"Erro para exportar a lista: {e}")
                return
            
    # --------- Editar nome da lista ----------
    
    def editar_nome_lista(self, id_lista, tipo):
        try:
            
            nome, verificacao = QtWidgets.QInputDialog.getText(self,
            "Editar nome da lista",
            "Coloque o novo nome da lista:"
            )
            
            if not verificacao:
                return
            
            if tipo == "meta":
                cursor.execute("UPDATE metas SET titulo = ? WHERE id = ?;", (nome, id_lista,))
                conexao.commit()
                
                self.mostrar_lista_metas()
                
                QtWidgets.QMessageBox.information(self, "Sucesso", "Nome da lista editado com sucesso!")
            elif tipo == "rotina":
                cursor.execute("UPDATE rotinas SET titulo = ? WHERE id = ?;", (nome, id_lista,))
                conexao.commit()
                                
                self.mostrar_rotinas()
                                
                QtWidgets.QMessageBox.information(self, "Sucesso", "Nome da rotina editado com sucesso!")
        
        except sqlite3.Error as e:
            QtWidgets.QMessageBox.critical(self, "Erro", f"Erro ao editar o nome : {e}")
            return
    
    # --------- Mostrar rotinas ---------
    
    def mostrar_rotinas(self):
        
        self.limpar_layout(self.layout_listas)
        
        try:
            
            cursor.execute('''SELECT titulo, id FROM rotinas''')
            
            nomes_id_listas = cursor.fetchall()
                                    
            if not nomes_id_listas and self.layout_listas.count() == 0:
                
                self.sem_metas = QtWidgets.QLabel("Nenhuma rotina cadastrada.")
                self.sem_metas.setObjectName("sem_metas")
                self.layout_listas.addWidget(self.sem_metas, alignment=QtCore.Qt.AlignmentFlag.AlignCenter | QtCore.Qt.AlignmentFlag.AlignTop)
            
            for lista in nomes_id_listas:
                nome_rotina = lista[0]
                id_rotina = lista[1]
        
                # --------- Frame ( Metas ) ----------
                        
                self.frame_metas = QtWidgets.QFrame()
                self.frame_metas.setObjectName("frame_metas")
                self.frame_metas.setMaximumHeight(70)
                self.frame_metas.setMaximumWidth(900)
                self.frame_metas.setSizePolicy(
                    QtWidgets.QSizePolicy.Policy.Expanding,
                    QtWidgets.QSizePolicy.Policy.Minimum,
                )
                self.layout_listas.addWidget(self.frame_metas)
            
                
                self.layout_metas = QtWidgets.QHBoxLayout(self.frame_metas)
                
                # ---------- Botão ( Meta ) ----------
                    
                self.btn_meta = QtWidgets.QPushButton(nome_rotina)
                self.btn_meta.setObjectName("btn_meta")
                self.btn_meta.setMaximumHeight(50)
                self.btn_meta.clicked.connect(lambda checked = False, id_rotina=id_rotina: self.ir_para_rotinas(id_rotina))
                
                self.layout_metas.addWidget(self.btn_meta)
                
                # ---------- Botão ( Editar o nome ) ----------
                
                self.btn_editar_nome = QtWidgets.QPushButton("Editar nome")
                self.btn_editar_nome.setObjectName("btn_editar_nome")
                self.btn_editar_nome.setMaximumHeight(30)
                self.btn_editar_nome.setMaximumWidth(60)
                self.btn_editar_nome.clicked.connect(lambda checked = False, id_lista=id_rotina, tipo="rotina": self.editar_nome_lista(id_lista,tipo))
                self.layout_metas.addWidget(self.btn_editar_nome)
        
                # ---------- Botão ( exportar ) ----------
                
                self.btn_exportar = QtWidgets.QPushButton("Exportar")
                self.btn_exportar.setObjectName("btn_exportar")
                self.btn_exportar.setMaximumHeight(30)
                self.btn_exportar.setMaximumWidth(60)
                self.btn_exportar.clicked.connect(lambda checked = False, id_lista= id_rotina, tipo="rotina": self.exportar(id_lista, tipo))
                self.layout_metas.addWidget(self.btn_exportar)
                                
                # ---------- Botão ( Deletar ) ----------
                
                self.btn_deletar = QtWidgets.QPushButton("X")
                self.btn_deletar.setObjectName("btn_deletar")
                self.btn_deletar.setMaximumWidth(30)
                self.btn_deletar.setMaximumHeight(30)
                self.btn_deletar.clicked.connect(lambda checked = False, id_lista=id_rotina, tipo="rotina": self.deletar_lista(id_lista,tipo))
                self.layout_metas.addWidget(self.btn_deletar)
                           
                # ---------- Botão ( Ir para as rotinas ) ----------
                                
            self.btn_ir_rotinas = QtWidgets.QPushButton("Ir para as listas")
            self.btn_ir_rotinas.setObjectName("btn_ir_rotinas")
            self.btn_ir_rotinas.setMinimumHeight(40)
            self.btn_ir_rotinas.setMinimumWidth(200)
            self.btn_ir_rotinas.clicked.connect(self.mostrar_lista_metas)
            self.layout_listas.addWidget(self.btn_ir_rotinas, alignment=QtCore.Qt.AlignmentFlag.AlignCenter | QtCore.Qt.AlignmentFlag.AlignBottom)  
                                   
        except sqlite3.Error as e:
            QtWidgets.QMessageBox.critical(self, "Erro", f"Erro ao buscar as metas: {e}")
            return
                
# ---------- Tela Objetivos ----------

class tela_metas(QtWidgets.QWidget):
    tema_alterado = QtCore.Signal(str)
    
    def __init__(self, stack):
        super().__init__()
        
        self.stack = stack
        self.id_lista_atual = None
        
        self.layout = QtWidgets.QGridLayout(self)
        self.layout.setSpacing(0)
        self.layout.setContentsMargins(0,0,0,0)
        
        # ---------- Título ----------
        
        self.titulo = QtWidgets.QLabel("Metas e Objetivos !!")
        self.titulo.setObjectName("titulo_metas")
        self.titulo.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.titulo, 0, 1, 1, 2)
        
        # --------- Temas ----------
                
        self.temas = QtWidgets.QComboBox()
        self.temas.addItems(["dark", "light"])
        self.temas.setObjectName("temas")
        self.temas.setMinimumHeight(50)
        self.temas.setMinimumWidth(60)
        self.temas.currentTextChanged.connect(self.tema_alterado.emit)   
        self.layout.addWidget(self.temas, 0, 0)
        
        # --------- Botão ( Voltar ) ----------
        
        self.btn_voltar = QtWidgets.QPushButton("Voltar")
        self.btn_voltar.setObjectName("btn_voltar")
        self.btn_voltar.clicked.connect(self.voltar_para_lista)
        self.layout.addWidget(self.btn_voltar, 0, 3)
        
        # --------- Scroll ( Metas ) ------------
        
        self.scroll_metas = QtWidgets.QScrollArea()
        self.scroll_metas.setObjectName("scroll_metas")
        self.scroll_metas.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_metas.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll_metas.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        self.scroll_metas.setMinimumHeight(300)
        self.scroll_metas.setWidgetResizable(True)
        self.layout.addWidget(self.scroll_metas, 1, 0, 4, 4)
        
        # --------- Frame ( Lista de metas ) ----------
        
        self.frame_lista_meta = QtWidgets.QFrame()
        self.frame_lista_meta.setObjectName("frame_lista_meta")
        self.scroll_metas.setWidget(self.frame_lista_meta)
        
        self.layout_meta = QtWidgets.QVBoxLayout(self.frame_lista_meta, alignment=QtCore.Qt.AlignmentFlag.AlignTop)
        self.layout_meta.setAlignment(QtCore.Qt.AlignmentFlag.AlignTop | QtCore.Qt.AlignmentFlag.AlignHCenter)
        
        # ---------- Chamar a função ----------
        
        self.mostrar_metas()
        
        
        # --------- Botão Criar nova meta ---------
        
        self.btn_nova_meta = QtWidgets.QPushButton("Criar nova meta !")
        self.btn_nova_meta.setObjectName("btn_nova_meta")
        self.btn_nova_meta.clicked.connect(self.criar_meta)
        self.btn_nova_meta.setMinimumHeight(40)
        self.btn_nova_meta.setMaximumHeight(50)
        self.btn_nova_meta.setMinimumWidth(150)
        self.layout.addWidget(self.btn_nova_meta, 5, 0)
        
    # ---------- Funções ----------
        
    # --------- Pegar o id da lista ----------
        
    def pegar_id_lista(self, id_lista):
        self.id_lista_atual = id_lista
        self.mostrar_metas()
        
    # --------- Trocar Tela ----------
        
    def voltar_para_lista(self):
        self.stack.setCurrentIndex(1)
        
    # --------- Apagar layout --------
        
    def limpar_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
            elif item.layout() is not None:
                self.limpar_layout(item.layout())
                
    # ---------- Completar metas -----------  
                            
    def completar_meta(self, id, estado):
        novo_estado = "completo" if estado == "pendente" else "pendente"
        
        try:    
            
            cursor.execute(f"UPDATE lista_{int(self.id_lista_atual)} SET estado = ? WHERE id = ?", (novo_estado, id,))
            conexao.commit()
                   
        except sqlite3.Error as e:
            QtWidgets.QMessageBox.critical(self, "Erro", f"Erro ao buscar as metas: {e}")
            return        
        
        self.mostrar_metas()
                
    # ---------- Mostras todas as metas ----------
        
    def mostrar_metas(self):
            
        if self.id_lista_atual is None:
            return
                  
        self.limpar_layout(self.layout_meta)
        
        try:     
            cursor.execute(f"SELECT id, meta, estado FROM lista_{int(self.id_lista_atual)};")
            metas = cursor.fetchall()
            
            for id, nome_meta, estado in metas:
            
            # --------- Frame ( Objetivos ) ----------
                    
                self.frame_Obje = QtWidgets.QFrame()
                self.frame_Obje.setObjectName("frame_Obje")
                self.frame_Obje.setMinimumHeight(40)
                self.frame_Obje.setMaximumWidth(800)
                self.frame_Obje.setSizePolicy(
                    QtWidgets.QSizePolicy.Policy.Expanding,
                    QtWidgets.QSizePolicy.Policy.Minimum,
                )
                self.layout_meta.addWidget(self.frame_Obje)
                
                self.layout_Obje = QtWidgets.QHBoxLayout(self.frame_Obje)
            
            # --------- Botão ( Verificar ) ----------
            
                if estado == "pendente":
                        
                    self.btn_verificar = QtWidgets.QPushButton("O")
                    self.btn_verificar.setObjectName("btn_verificar_pendente")
                    self.btn_verificar.setFixedSize(30, 30)
                    self.btn_verificar.clicked.connect(lambda checked = False, id = id, estado = estado: self.completar_meta(id, estado) )
                    
                    self.layout_Obje.addWidget(self.btn_verificar)
                    
                elif estado == "completo":
                    
                    self.btn_verificar = QtWidgets.QPushButton("✔")
                    self.btn_verificar.setObjectName("btn_verificar")
                    self.btn_verificar.setFixedSize(30, 30)
                    self.btn_verificar.clicked.connect(lambda checked = False, id = id, estado = estado: self.completar_meta(id, estado) )

                    self.layout_Obje.addWidget(self.btn_verificar)
                else:
                    
                    self.btn_verificar = QtWidgets.QPushButton("E")
                    self.btn_verificar.setObjectName("btn_verificar_erro")
                    self.btn_verificar.setFixedSize(30, 30)
                    self.btn_verificar.clicked.connect(lambda checked = False, id = id, estado = estado: self.completar_meta(id, estado) )

                    self.layout_Obje.addWidget(self.btn_verificar)    
                                   
            # --------- Objetivo ----------
               
                self.objetivo = QtWidgets.QLabel("\u200b".join(nome_meta))
                self.objetivo.setObjectName("objetivo")
                self.objetivo.setMaximumWidth(600)
                self.objetivo.setMinimumHeight(50)
                self.objetivo.setWordWrap(True)
                self.objetivo.setTextInteractionFlags(QtCore.Qt.TextInteractionFlag.NoTextInteraction) 
                self.objetivo.setAlignment(QtCore.Qt.AlignmentFlag.AlignHCenter)
                self.layout_Obje.addWidget(self.objetivo, stretch= 1)
                
            # --------- Botão ( Editar ) ----------
            
                self.btn_editar = QtWidgets.QPushButton("E")
                self.btn_editar.setObjectName("btn_editar")
                self.btn_editar.setFixedSize(30, 30)
                self.btn_editar.clicked.connect(lambda checked = False, id =id, meta_atual = nome_meta: self.editar_meta(id, meta_atual))
                self.layout_Obje.addWidget(self.btn_editar)
                
            # --------- Botão ( Deletar ) ----------
                    
                self.btn_deletar = QtWidgets.QPushButton("X")
                self.btn_deletar.setObjectName("btn_deletar_meta")
                self.btn_deletar.setFixedSize(30, 30)
                self.btn_deletar.clicked.connect(lambda checked = False, id = id: self.apagar_meta(id))
                self.layout_Obje.addWidget(self.btn_deletar)
                
            # --------- Chamada de função ----------
            
                self.mostrar_prazo()
                    
                
        except sqlite3.Error as e:
            QtWidgets.QMessageBox.critical(self, "Erro", f"Erro ao buscar as metas: {e}")
            return
        
    # --------- Deletar Meta ----------
    
    def apagar_meta(self, id_meta):
        
        try:
            cursor.execute(f"DELETE FROM lista_{int(self.id_lista_atual)} WHERE id = ?;", (id_meta,))
            conexao.commit()
            
            self.mostrar_metas()
        
        except sqlite3.Error as e:
            QtWidgets.QMessageBox.critical(self, "Erro", f"Erro ao buscar as metas: {e}")
            return               
    
    # --------- Criar Meta -----------
    def criar_meta(self):
        
        meta_nova, confirmacao = QtWidgets.QInputDialog.getText(self, "Nova meta", "Nome da meta: ")
        
        if not confirmacao:
            return
        
        if confirmacao and meta_nova.strip() == "":
            QtWidgets.QMessageBox.critical(self,"Error", "Coloque um valor novo para a meta")
            return

        try:
            
            cursor.execute(f"INSERT INTO lista_{int(self.id_lista_atual)} (meta, id_lista) VALUES (?, ?)", (meta_nova, int(self.id_lista_atual)))
            conexao.commit()
            
            self.mostrar_metas()
            
        except sqlite3.Error as e:
            QtWidgets.QMessageBox.critical(self, "Erro", f"Erro ao criar meta: {e}")
            return  
           
    # -------- Editar Meta -----------
    
    def editar_meta(self, id_meta, meta_atual):
        
        nova_meta, confirmacao = QtWidgets.QInputDialog.getText(self, "Editar meta", "Coloque como a meta vai ficar !", text=meta_atual)

        if not confirmacao:
            return
        
        if confirmacao and  nova_meta.strip() is None:
            return
        
        try:
            
            cursor.execute(f"UPDATE lista_{int(self.id_lista_atual)} SET meta = ? WHERE id = ? ;", (nova_meta, id_meta))
            conexao.commit()
            
            self.mostrar_metas()
                        
        except sqlite3.Error as e :
            QtWidgets.QMessageBox.critical(self, "Erro", f"Erro ao editar : {e}")
            return  
                          
    # -------- Mostrar Prazo ---------
    
    def mostrar_prazo(self):
        
        try:
            
            cursor.execute(f"SELECT prazo FROM metas WHERE id = {int(self.id_lista_atual)} ;")
            
            prazo = datetime.strptime(cursor.fetchone()[0], "%Y-%m-%d")
            prazo_formatado = prazo.strftime("%d/%m/%Y")
            
            prazo_comparação = prazo.date()
            data_atual = date.today()
            dias_restantes = (prazo_comparação - data_atual).days
            
            if dias_restantes > 0:
                 
            # --------- Prazo -------------
                        
                self.prazo_final = QtWidgets.QLabel(f"Você ainda tem {dias_restantes} dias \n prazo final: " + prazo_formatado)
                self.prazo_final.setObjectName("prazo_final")
                self.prazo_final.setMinimumHeight(50)
                self.prazo_final.setWordWrap(True)
                self.prazo_final.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
                
                self.layout.addWidget(self.prazo_final, 5, 1, 1, 2)

            elif dias_restantes == 0:
                
            # --------- Prazo -------------
                                        
                self.prazo_final = QtWidgets.QLabel(f"Você só tem até hoje, vamos nessa !! \n prazo final: " + prazo_formatado)
                self.prazo_final.setObjectName("prazo_final")
                self.prazo_final.setMinimumHeight(50)
                self.prazo_final.setWordWrap(True)
                self.prazo_final.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
                
                self.layout.addWidget(self.prazo_final, 5, 1, 1, 2)
                
            elif dias_restantes < 0:
                
            # --------- Prazo -------------
                                        
                self.prazo_final = QtWidgets.QLabel(f"Você perdeu por {abs(dias_restantes)} dias \n prazo final: " + prazo_formatado)
                self.prazo_final.setObjectName("prazo_final")
                self.prazo_final.setMinimumHeight(50)
                self.prazo_final.setWordWrap(True)
                self.prazo_final.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
                
                self.layout.addWidget(self.prazo_final, 5, 1, 1, 2)
            
            else:
                
            # --------- Prazo -------------
                                        
                self.prazo_final = QtWidgets.QLabel(f"Erro")
                self.prazo_final.setObjectName("prazo_final")
                self.prazo_final.setMinimumHeight(50)
                self.prazo_final.setWordWrap(True)
                self.prazo_final.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
                
                self.layout.addWidget(self.prazo_final, 5, 1, 1, 2)

            # --------- Aviso --------
                
                QtWidgets.QMessageBox.critical(self, "Erro", f"Erro em mostrar o prazo")

            
            # --------- Botão ( Editar Prazo ) ----------
            
            self.btn_editar_prazo = QtWidgets.QPushButton("Editar Prazo")
            self.btn_editar_prazo.setObjectName("btn_editar_prazo")
            self.btn_editar_prazo.setMinimumHeight(40)
            self.btn_editar_prazo.setMaximumHeight(50)
            self.btn_editar_prazo.setMinimumWidth(150)
            self.btn_editar_prazo.clicked.connect(self.editar_prazo)
            self.layout.addWidget(self.btn_editar_prazo, 5, 3)
            
        except sqlite3.Error as e:
            QtWidgets.QMessageBox.critical(self, "Erro", f"Erro em mostrar o prazo: {e}")
            return
    
    # --------- Editar Prazo ----------
    
    def editar_prazo(self):
        try:
            
            dialog = QtWidgets.QDialog(self)
            dialog.setWindowTitle("Editar Prazo")
            
            layout_dialog = QtWidgets.QVBoxLayout(dialog)
            
            campo = QtWidgets.QDateEdit(QtCore.QDate.currentDate())
            campo.setCalendarPopup(True)
            layout_dialog.addWidget(campo)
            
            botoes = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.StandardButton.Ok 
            | QtWidgets.QDialogButtonBox.StandardButton.Cancel)
            
            botoes.accepted.connect(dialog.accept)
            botoes.rejected.connect(dialog.reject)
            layout_dialog.addWidget(botoes)
            
            if dialog.exec() == QtWidgets.QDialog.DialogCode.Accepted:
                novo_prazo = campo.date().toString("yyyy-MM-dd")
                cursor.execute("UPDATE metas SET prazo = ? WHERE id = ?;", (novo_prazo, int(self.id_lista_atual),))
                conexao.commit()
                
                self.mostrar_prazo()
            else:
                return
            
        except sqlite3.Error as e:
            QtWidgets.QMessageBox.critical(self, "Erro", f"Erro ao editar o prazo: {e}")
            return     
# ---------- Tela Criação de listas ---------- 

class tela_criacao(QtWidgets.QWidget):
    tema_alterado = QtCore.Signal(str)
    
    def __init__(self, stack):
        super().__init__()
        
        self.stack = stack
        self.tipos_lista = {
            "Metas": "metas",
            "Rotinas": "rotinas"
        }
        self.lista_input = []
        
        self.layout = QtWidgets.QGridLayout(self)
        self.layout.setSpacing(0)
        self.layout.setContentsMargins(0,0,0,0)
        
        # ---------- Título ----------
        
        self.titulo = QtWidgets.QLabel("Criação de Lista !!")
        self.titulo.setObjectName("titulo_criacao")
        self.titulo.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.titulo, 0, 1, 1, 2)
        
        #--------- Botão ( Voltar ) ----------
        
        self.btn_voltar = QtWidgets.QPushButton("Voltar")
        self.btn_voltar.setObjectName("btn_voltar")
        self.btn_voltar.clicked.connect(self.voltar_para_inicial)
        self.layout.addWidget(self.btn_voltar, 0, 3)
        
        # --------- Temas ----------
        
        self.temas = QtWidgets.QComboBox()
        self.temas.addItems(["dark", "light"])
        self.temas.setObjectName("temas")
        self.temas.setMinimumHeight(50)
        self.temas.setMinimumWidth(60)
        self.temas.currentTextChanged.connect(self.tema_alterado.emit)
        self.layout.addWidget(self.temas, 0, 0)
        
        # --------- Frame ( Criação de Lista ) ----------
        
        self.frame_criacao = QtWidgets.QFrame()
        self.frame_criacao.setObjectName("frame_criacao")
        self.layout.addWidget(self.frame_criacao, 1, 0, 4, 4)
        
        self.layout_criacao = QtWidgets.QFormLayout(self.frame_criacao)
        
        # ---------- Campo ( titulo da Lista ) ----------
            
        self.input_titulo_lista = QtWidgets.QLineEdit()
        self.input_titulo_lista.setObjectName("input_titulo_lista")
        self.input_titulo_lista.setMinimumHeight(30)
        self.input_titulo_lista.setPlaceholderText("Digite o título da lista")
        self.layout_criacao.addRow("Título da Lista:", self.input_titulo_lista)
        
        # ---------- Campo ( Tipo de Lista ) ----------
        
        self.input_tipo_lista = QtWidgets.QComboBox()
        self.input_tipo_lista.setObjectName("input_tipo_lista")
        self.input_tipo_lista.addItems(list(self.tipos_lista.keys()))
        self.input_tipo_lista.setMinimumHeight(30)
        self.input_tipo_lista.currentTextChanged.connect(self.travar_destravar_campos)
        self.layout_criacao.addRow("Tipo de Lista:", self.input_tipo_lista)
        
        # ---------- Scroll ( Metas ) ----------
        
        self.scroll_meta = QtWidgets.QScrollArea()
        self.scroll_meta.setObjectName("scroll_meta")
        self.scroll_meta.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_meta.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll_meta.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        self.scroll_meta.setMinimumHeight(250)
        self.scroll_meta.setWidgetResizable(True)
        self.layout_criacao.addRow("Metas: ",self.scroll_meta)
        
        # ---------- Frame ( Metas ) --------
        
        self.frame_scroll_meta = QtWidgets.QFrame()
        self.frame_scroll_meta.setObjectName("frame_scroll_meta")
        self.scroll_meta.setWidget(self.frame_scroll_meta)
        
        self.layout_meta = QtWidgets.QVBoxLayout(self.frame_scroll_meta)
        self.layout_meta.setAlignment(QtCore.Qt.AlignmentFlag.AlignTop)
        self.layout_meta.setSpacing(20)
        
    
        # ---------- Frame ( Nova Meta ) --------
            
        self.frame_nova_meta = QtWidgets.QFrame()
        self.frame_nova_meta.setObjectName("frame_nova_meta")
        self.frame_nova_meta.setMinimumHeight(80)
        self.frame_nova_meta.setMaximumHeight(100)
        self.frame_nova_meta.setMaximumWidth(800)
        self.frame_nova_meta.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding,
            QtWidgets.QSizePolicy.Policy.Minimum,
        )
        self.layout_meta.addWidget(self.frame_nova_meta)
        
        self.layout_nova_meta = QtWidgets.QVBoxLayout(self.frame_nova_meta)
        
        # ---------- Titulo ( Nova meta ) ---------
        
        self.titulo_nova_meta = QtWidgets.QLabel(f"Meta {1}")
        self.titulo_nova_meta.setObjectName("titulo_nova_meta")
        self.layout_nova_meta.addWidget(self.titulo_nova_meta, alignment=QtCore.Qt.AlignmentFlag.AlignLeft)
        
        # ---------- Campo ( Nova meta ) ---------
        
        input_nova_meta = QtWidgets.QLineEdit()
        input_nova_meta.setObjectName("input_nova_meta")
        input_nova_meta.setMinimumHeight(30)
        input_nova_meta.setMaximumHeight(40)
        input_nova_meta.setMinimumWidth(200)
        input_nova_meta.setPlaceholderText("Insira sua nova meta")
        self.layout_nova_meta.addWidget(input_nova_meta)
        self.lista_input.append(input_nova_meta)
            
        # ---------- Botão ( Nova meta ) --------
        
        self.btn_nova_meta_criacao = QtWidgets.QPushButton("Nova Meta")
        self.btn_nova_meta_criacao.setObjectName("btn_nova_meta_criacao")
        self.btn_nova_meta_criacao.setMinimumWidth(150)
        self.btn_nova_meta_criacao.setMaximumWidth(300)
        self.btn_nova_meta_criacao.setMinimumHeight(50)
        self.btn_nova_meta_criacao.setMaximumHeight(80)
        self.btn_nova_meta_criacao.clicked.connect(self.criar_meta_nova)
        self.layout_meta.addWidget(self.btn_nova_meta_criacao, alignment=QtCore.Qt.AlignmentFlag.AlignBottom | QtCore.Qt.AlignmentFlag.AlignHCenter)
        
        # ---------- Campo ( Prazo ) ----------
            
        self.input_prazo = QtWidgets.QDateEdit()
        self.input_prazo.setObjectName("input_prazo")
        self.input_prazo.setCalendarPopup(True)
        self.input_prazo.setDate(QtCore.QDate.currentDate())
        self.input_prazo.setMinimumHeight(30)
        self.layout_criacao.addRow("Prazo:", self.input_prazo)

        # --------- Botão ( Enviar Lista ) ----------
        
        self.btn_enviar = QtWidgets.QPushButton("Enviar Lista")
        self.btn_enviar.setObjectName("btn_enviar")
        self.btn_enviar.clicked.connect(self.criar_metas)
        self.btn_enviar.setMinimumHeight(35)
        self.layout.addWidget(self.btn_enviar, 5, 1)
        
        # --------- Botão ( Limpar Campos ) ----------
        
        self.btn_limpar = QtWidgets.QPushButton("Limpar Campos")
        self.btn_limpar.setObjectName("btn_limpar")
        self.btn_limpar.setMinimumHeight(35)
        self.btn_limpar.clicked.connect(self.limpar_campos)
        self.layout.addWidget(self.btn_limpar, 5, 2)

    # --------- Funções ----------
    # --------- Trocar Tela ----------
        
    def voltar_para_inicial(self):
        self.stack.setCurrentIndex(0) 
        
    # ---------- Funções de Limpeza ----------
        
    def limpar_campos(self): 
        self.input_titulo_lista.clear()
        self.input_prazo.setDate(QtCore.QDate.currentDate())
        
        for i in range(self.layout_meta.count() - 2, 0, -1):
            item = self.layout_meta.takeAt(i)
            if item is not None and item.widget() is not None:
                item.widget().deleteLater()
            
        self.lista_input = self.lista_input[:1]
        self.lista_input[0].clear()
        
    # ----------- Validar Campos ----------
        
    def validar_campos(self):
        
        if not self.input_titulo_lista.text().strip():
            QtWidgets.QMessageBox.warning(self, "Erro", "O Título da Lista não pode estar vazio.")
            self.input_titulo_lista.setFocus()
            return False
        
        if len(self.input_titulo_lista.text().strip()) > 20:
            QtWidgets.QMessageBox.warning(self, "Erro", "O Título da Lista não pode ter mais de 20 caracteres.")
            self.input_titulo_lista.setFocus()
            return False
            
        return True
    
    # ----------- Criar Metas ----------
    
    def criar_metas(self):
        
        if not self.validar_campos():
            return
        
        tipo = self.tipos_lista[self.input_tipo_lista.currentText()]
        
        if tipo == "metas":
            titulo = self.input_titulo_lista.text().strip()
            metas = [c.text().strip() for c in self.lista_input if c.text().strip()]
            prazo = self.input_prazo.date().toString("yyyy-MM-dd")
            
            if not metas:
                QtWidgets.QMessageBox.critical(self, "Erro", "Adicione pelo menos uma meta.")
                return
            
            try:
                
                cursor.execute("""
                    SELECT titulo FROM metas WHERE titulo = ?""", (titulo,))
                
                verificacao = cursor.fetchall()
                
                if  len(verificacao) == 0:
                    cursor.execute("""
                        INSERT INTO metas (titulo, prazo) VALUES (?, ?);
                    """, (titulo, prazo))
                    
                    id_lista = cursor.lastrowid
                    
                    cursor.execute(f"""
                        CREATE TABLE IF NOT EXISTS lista_{id_lista} (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            meta TEXT NOT NULL,
                            id_lista INTEGER,
                            estado TEXT DEFAULT 'pendente',
                            FOREIGN KEY (id_lista) REFERENCES metas(id)
                        );
                    """)
                    
                    for meta in metas:
                        cursor.execute(f"""
                            INSERT INTO lista_{id_lista} (meta, id_lista) VALUES (?, ?);
                        """, (meta, id_lista))
                        
                    conexao.commit()
                    
                    QtWidgets.QMessageBox.information(self, "Sucesso", "Lista de metas criada com sucesso!")
                    
                else:
                    QtWidgets.QMessageBox.critical(self, "Erro", "Já existe uma lista com esse nome")
                    return
            except sqlite3.Error as e:
                QtWidgets.QMessageBox.critical(self, "Erro", f"Erro ao criar a lista: {e}")
                return
            
        elif tipo == "rotinas":
            titulo = self.input_titulo_lista.text().strip()
            
            try:
                cursor.execute("SELECT COUNT(*) FROM rotinas WHERE titulo = ?", (titulo,))
                if cursor.fetchone()[0] != 0:
                    QtWidgets.QMessageBox.critical(self, "Erro", "Já existe uma rotina com esse nome.")
                    return
                
                cursor.execute("""
                    INSERT INTO rotinas (titulo) VALUES (?);
                """, (titulo,))
                
                id_rotina = cursor.lastrowid
                
                cursor.execute(f"""
                    CREATE TABLE IF NOT EXISTS lista_rotinas_{id_rotina} (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        id_rotina INTEGER,
                        horas INTEGER,
                        segunda TEXT NULL,
                        terca TEXT NULL,
                        quarta TEXT NULL,
                        quinta TEXT NULL,
                        sexta TEXT NULL,
                        sabado TEXT NULL,
                        domingo TEXT NULL,
                        FOREIGN KEY (id_rotina) REFERENCES rotinas(id)
                    );
                """)
                
                for i in range(10):
                    cursor.execute(f"""
                        INSERT INTO lista_rotinas_{id_rotina} (id_rotina, horas) VALUES (?, ?);
                    """, (id_rotina, (6 + 2 * i) % 24))
                
                conexao.commit()
                
                QtWidgets.QMessageBox.information(self, "Sucesso", "Rotina criada com sucesso!")
                
            except sqlite3.Error as e:
                QtWidgets.QMessageBox.critical(self, "Erro", f"Erro ao criar a lista: {e}")
                conexao.rollback()
                return
        else:
            QtWidgets.QMessageBox.critical(self, "Erro", "Tipo de lista inválido.")
            return

        self.limpar_campos()
        self.stack.setCurrentIndex(0)

    # ----------- Travar Campos ----------
    
    def travar_destravar_campos(self, texto):
        if texto == "Metas":
            self.scroll_meta.setEnabled(True)
            self.input_prazo.setReadOnly(False)
        elif texto == "Rotinas":
            self.scroll_meta.setEnabled(False)
            self.input_prazo.setReadOnly(True)
        else:
            return

    # ----------- Criar meta nova ----------
    
    def criar_meta_nova(self):
        # ---------- Frame ( Nova Meta ) --------
                    
        frame_nova_meta = QtWidgets.QFrame()
        frame_nova_meta.setObjectName("frame_nova_meta")
        frame_nova_meta.setMinimumHeight(80)
        frame_nova_meta.setMaximumHeight(100)
        frame_nova_meta.setMaximumWidth(800)
        frame_nova_meta.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding,
            QtWidgets.QSizePolicy.Policy.Minimum,
        )
        pos = self.layout_meta.indexOf(self.btn_nova_meta_criacao)
        self.layout_meta.insertWidget(pos,frame_nova_meta)
        
        layout_nova_meta = QtWidgets.QVBoxLayout(frame_nova_meta)
        
        # ---------- Titulo ( Nova meta ) ---------
        
        titulo_nova_meta = QtWidgets.QLabel(f"Meta {len(self.lista_input) + 1}")
        titulo_nova_meta.setObjectName("titulo_nova_meta")
        layout_nova_meta.addWidget(titulo_nova_meta, alignment=QtCore.Qt.AlignmentFlag.AlignLeft)
        
        # ---------- Campo ( Nova meta ) ---------
        
        input_nova_meta = QtWidgets.QLineEdit()
        input_nova_meta.setObjectName("input_nova_meta")
        input_nova_meta.setMinimumHeight(30)
        input_nova_meta.setMaximumHeight(40)
        input_nova_meta.setMinimumWidth(200)
        input_nova_meta.setPlaceholderText("Insira sua nova meta")
        layout_nova_meta.addWidget(input_nova_meta)

        self.lista_input.append(input_nova_meta)
        

# ---------- Tela Rotinas -----------

class tela_rotinas(QtWidgets.QWidget):
    tema_alterado = QtCore.Signal(str)
    
    def __init__(self, stack):
        super().__init__()
        
        self.stack = stack
        self.id_rotina_atual = None
        
        self.layout = QtWidgets.QGridLayout(self)
        self.layout.setSpacing(0)
        self.layout.setContentsMargins(0,0,0,0)
        
        # ---------- Título ----------
        
        self.titulo = QtWidgets.QLabel(f"Rotina !! - Hoje é {self.pegar_dia()}")
        self.titulo.setObjectName("titulo_rotinas")
        self.titulo.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.titulo, 0, 1, 1, 2)
        
        # --------- Botão ( Voltar ) ----------
        
        self.btn_voltar = QtWidgets.QPushButton("Voltar")
        self.btn_voltar.setObjectName("btn_voltar")
        self.btn_voltar.clicked.connect(self.voltar_para_lista)
        self.layout.addWidget(self.btn_voltar, 0, 3)
        
        # --------- Temas ----------
        
        self.temas = QtWidgets.QComboBox()
        self.temas.addItems(["dark", "light"])
        self.temas.setObjectName("temas")
        self.temas.setMinimumHeight(50)
        self.temas.setMinimumWidth(60)
        self.temas.currentTextChanged.connect(self.tema_alterado.emit)
        self.layout.addWidget(self.temas, 0, 0)
        
        # --------- Frame ( Rotina ) --------
        
        self.frame_rotina = QtWidgets.QFrame()
        self.frame_rotina.setObjectName("frame_rotina")
        self.frame_rotina.setMinimumHeight(400)
        self.layout.addWidget(self.frame_rotina, 1, 0 , 2, 4)
        
        self.layout_rotina = QtWidgets.QVBoxLayout(self.frame_rotina)
        self.layout_rotina.setContentsMargins(0,0,0,0)
        self.layout_rotina.setSpacing(0)
        
        # --------- Botão ( Salvar Rotina ) ---------
        
        self.btn_salvar_rotina = QtWidgets.QPushButton("Salvar Rotina")
        self.btn_salvar_rotina.setObjectName("btn_salvar_rotina")
        self.btn_salvar_rotina.setMinimumHeight(40)
        self.btn_salvar_rotina.setMaximumHeight(50)
        self.btn_salvar_rotina.setMinimumWidth(150)
        self.btn_salvar_rotina.clicked.connect(self.salvar_rotina)
        self.layout.addWidget(self.btn_salvar_rotina, 3, 0)
        
        # --------- Botão ( Limpar Rotina ) ---------
        
        self.btn_limpar_rotina = QtWidgets.QPushButton("Limpar Rotina")
        self.btn_limpar_rotina.setObjectName("btn_limpar_rotina")
        self.btn_limpar_rotina.setMinimumHeight(40)
        self.btn_limpar_rotina.setMaximumHeight(50)
        self.btn_limpar_rotina.setMinimumWidth(150)
        self.btn_limpar_rotina.clicked.connect(self.limpar_rotina)
        self.layout.addWidget(self.btn_limpar_rotina, 3, 3)
        
        # ---------- Botão ( Editar Horarios) --------
        
        self.btn_editar_horarios = QtWidgets.QPushButton("Editar Horarios")
        self.btn_editar_horarios.setObjectName("btn_editar_horarios")
        self.btn_editar_horarios.setMinimumHeight(40)
        self.btn_editar_horarios.setMaximumHeight(50)
        self.btn_editar_horarios.setMinimumWidth(150)
        self.btn_editar_horarios.clicked.connect(self.editar_horarios)
        self.layout.addWidget(self.btn_editar_horarios, 3, 2)
                
        # ---------- Chamada da função ----------
        
        self.mostrar_rotina()
 
    # ---------- Funções ----------
    
    # --------- Trocar Tela ----------
    
    def voltar_para_lista(self):
        self.stack.setCurrentIndex(1)
     
    # --------- Pegar id da rotina ----------
    
    def pegar_id_rotina(self, id_rotina):
        self.id_rotina_atual = id_rotina
        self.mostrar_rotina()
     
    # --------- Limpar Layout ----------
    
    def limpar_layout(self,layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
            elif item.layout() is not None:
                self.limpar_layout(item.layout())
     
    # --------- Editar horarios ---------
    
    def editar_horarios(self):
        
        horarios = {
            "00h" : 0,
            "01h" : 1,
            "02h" : 2,
            "03h" : 3,
            "04h" : 4,
            "05h": 5,
            "06h": 6,
            "07h": 7,
            "08h": 8,
            "09h": 9,
            "10h": 10,
            "11h": 11,
            "12h": 12,
            "13h": 13,
            "14h": 14,
            "15h": 15,
            "16h": 16,
            "17h": 17,
            "18h": 18,
            "19h": 19,
            "20h": 20,
            "21h": 21,
            "22h": 22,
            "23h": 23,
                 
        }
        
        horario, verificacao = QtWidgets.QInputDialog.getItem(self,
        "Horario novo",
        "Coloque o novo horario de inicio: ",
        list(horarios.keys()),
        0,
        False
        )
        
        if not verificacao:
            return
        
        horario = horarios[horario]
        try:
            
            for hora in range(10):
                valor = (horario + 2 * hora) % 24
                    
                cursor.execute(f"UPDATE lista_rotinas_{int(self.id_rotina_atual)} SET horas = ? WHERE id = ? ;", (valor, hora + 1)) 

            conexao.commit()
            
        except (ValueError, sqlite3.Error) as e :
            QtWidgets.QMessageBox.critical(self, "Erro", f"Erro a atulizar os horarios: {e}")
            return
            
        self.mostrar_rotina()
        
    # --------- Pegar horarios --------
    
    def pegar_horarios(self):
        try:
            cursor.execute(f"SELECT horas FROM lista_rotinas_{int(self.id_rotina_atual)}")
            
            lista = [f"{hora[0]}h".zfill(3) for hora in cursor.fetchall()]
            
            return lista
        
        except (ValueError, sqlite3.Error)  as e :
            QtWidgets.QMessageBox.critical(self, "Erro", "Erro ao pegar os horarios")
            return
    
    # --------- Pegar dia ---------
    
    def pegar_dia(self):
        num = date.today().weekday()
        
        lista = ("Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo")
        
        return lista[num]
       
    # --------- Mostrar Rotina ----------
        
    def mostrar_rotina(self):
        
        if self.id_rotina_atual is None:
            return
        
        self.limpar_layout(self.layout_rotina)
        
        cabecalho = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
        
        header = self.pegar_horarios()
        
        # -------- Tabela ( Rotina ) --------
        
        self.tabela_rotina = QtWidgets.QTableWidget(10, len(cabecalho))
        self.tabela_rotina.setObjectName("tabela_rotina")
        self.tabela_rotina.setHorizontalHeaderLabels(cabecalho)
        self.tabela_rotina.setWordWrap(True)
        self.tabela_rotina.setTextElideMode(QtCore.Qt.TextElideMode.ElideNone)
        self.tabela_rotina.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeMode.Stretch)
        self.tabela_rotina.setVerticalHeaderLabels(header)
        self.tabela_rotina.verticalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeMode.Stretch)
        
        try:
            
            cursor.execute(f"SELECT segunda, terca, quarta, quinta, sexta, sabado, domingo FROM lista_rotinas_{int(self.id_rotina_atual)};")
            
            valores =  cursor.fetchall()
            
            num = date.today().weekday()
            
            
            
            for i, linha in enumerate(valores):
                for j,valor in enumerate(linha):
                    if num == j:
                        texto = "" if valor is None else str(valor)
                        editor = QtWidgets.QTextEdit()
                        editor.setObjectName("celula_rotina_hoje")
                        editor.setPlainText(texto)
                        editor.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
                        editor.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAsNeeded)
                        editor.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
                        editor.setLineWrapMode(QtWidgets.QTextEdit.LineWrapMode.WidgetWidth)
                        self.tabela_rotina.setCellWidget(i, j, editor)
                    else:
                        texto = "" if valor is None else str(valor)
                        editor = QtWidgets.QTextEdit()
                        editor.setObjectName("celula_rotina")
                        editor.setPlainText(texto)
                        editor.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
                        editor.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAsNeeded)
                        editor.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
                        editor.setLineWrapMode(QtWidgets.QTextEdit.LineWrapMode.WidgetWidth)
                        self.tabela_rotina.setCellWidget(i, j, editor)
                    
            
        except sqlite3.Error as e:
            QtWidgets.QMessageBox
        
        self.layout_rotina.addWidget(self.tabela_rotina)
            
    # --------- Salvar Rotina ----------
    def salvar_rotina(self):
        
        for linha_index in range(self.tabela_rotina.rowCount()):
            id_linha = linha_index + 1
            valores_da_linha = []
            
            for coluna in range(7):
                editor = self.tabela_rotina.cellWidget(linha_index, coluna)
                texto = editor.toPlainText() if editor else ""
                valores_da_linha.append(texto)
            
            try:
                query = f'''UPDATE lista_rotinas_{int(self.id_rotina_atual)} SET 
                    segunda = ?, terca = ?, quarta = ?, quinta = ?, sexta = ?, sabado = ?, domingo = ? WHERE id = ? ;'''
                
                dados_query = valores_da_linha + [id_linha]
                
                cursor.execute(query, dados_query)
                
                conexao.commit()
                
        

            
            except sqlite3.Error as e:
                conexao.rollback()
                QtWidgets.QMessageBox.critical(self, "Erro", f"Erro ao salvar a rotina: {e}")
                return
            
        QtWidgets.QMessageBox.information(self, "Sucesso", "Rotina salva com sucesso!")
    
    # -------- Limpar Rotina --------
    
    def limpar_rotina(self):
        
        valores_input = {
            "Não" : False,
            "Sim" : True
        }
        
        valor, verificacao = QtWidgets.QInputDialog.getItem(self,
                "Confirmação",
                "Quer mesmo apagar a rotina ?",
                list(valores_input.keys()),
                0,
                False
                )
        
        if not verificacao:
            return
        
        valor = valores_input[valor]
        
        if valor == False:
            return
        elif valor == True:
            for id in range(11):
                try:
                    cursor.execute(f'''UPDATE lista_rotinas_{int(self.id_rotina_atual)} SET segunda = NULL, terca = NULL, quarta = NULL, quinta = NULL, sexta = NULL, sabado = NULL, domingo = NULL WHERE id = ?''' , (id,))
                    conexao.commit()
                except sqlite3.Error as e:
                    QtWidgets.QMessageBox.critical(self, "Erro", f"Erro ao limpar a rotina: {e}")
                    return
                        
            QtWidgets.QMessageBox.information(self, "Sucesso", "Rotina limpa com sucesso!")
                
            self.mostrar_rotina()
        else:
            return
    
# ---------- Tela Principal ----------

class tela_principal(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.pasta_temas = self.caminho_recurso("styles")

        self.setWindowTitle("Lista de Objetivos")
        self.resize(600, 500)
        
            
        self.stack = QtWidgets.QStackedWidget()
        self.setContentsMargins(0, 0, 0, 0)
        self.setCentralWidget(self.stack)
        
        self.tela_inicial = tela_inicial(self.stack)
        self.tela_lista = tela_lista(self.stack)
        self.tela_metas = tela_metas(self.stack)
        self.tela_criacao = tela_criacao(self.stack)
        self.tela_rotinas = tela_rotinas(self.stack)
        
        self.stack.addWidget(self.tela_inicial)
        self.stack.addWidget(self.tela_lista)
        self.stack.addWidget(self.tela_metas)
        self.stack.addWidget(self.tela_criacao)
        self.stack.addWidget(self.tela_rotinas)
        
        self.stack.setCurrentIndex(0)
        
        for tela in (self.tela_inicial, self.tela_lista, self.tela_metas, self.tela_criacao, self.tela_rotinas):
            tela.tema_alterado.connect(self.trocar_tema)

        self.trocar_tema("dark")
        
        self.tela_lista.lista_atual.connect(self.tela_metas.pegar_id_lista)
        
        self.tela_lista.rotina_atual.connect(self.tela_rotinas.pegar_id_rotina)
        
    # ---------- Funções ----------
    
    # --------- Caminho dos temas ---------
    
    def caminho_recurso(self, relativo):
        
        base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(base, relativo)
    
    # --------- Trocar temas ---------
        
    def trocar_tema(self, tema):
        caminho_qss = os.path.join(self.pasta_temas, f"{tema}.qss")

        if not os.path.exists(caminho_qss):
            print(f"Arquivo de estilo não encontrado: {caminho_qss}")
            return

        with open(caminho_qss, "r", encoding="utf-8") as arquivo:
            self.setStyleSheet(arquivo.read())  

        for tela in (self.tela_inicial, self.tela_lista, self.tela_metas, self.tela_criacao, self.tela_rotinas):
            combo = tela.temas
            combo.blockSignals(True)
            combo.setCurrentText(tema)
            combo.blockSignals(False) 

# ---------- Main ----------
           
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    app.setApplicationName("ListaDeObjetivos")
    janela = tela_principal()
    janela.show()
    sys.exit(app.exec())