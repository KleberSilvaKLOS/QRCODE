import customtkinter as ctk
import qrcode
from PIL import Image
import os
from datetime import datetime
from pathlib import Path
import re

class QRCodeGeneratorApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Configurações da Janela Principal
        self.title("Gerador de QR Code Profissional")
        self.geometry("450x600")
        self.resizable(False, False)
        
        # Define o tema (System, Dark ou Light)
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        # Variáveis
        self.current_qr_image = None
        self.input_text = ctk.StringVar()
        self.input_text.trace_add("write", self.generate_qr_realtime)

        # Layout da Interface
        self.build_ui()

        # Gera um QR Code vazio inicial
        self.generate_qr("")

    def build_ui(self):
        # Título
        self.title_label = ctk.CTkLabel(self, text="Gerador de QR Code", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.pack(pady=(20, 10))

        # Campo de Entrada
        self.entry = ctk.CTkEntry(
            self, 
            textvariable=self.input_text,
            placeholder_text="Digite o texto ou URL (ex: Expresso de Hogwarts)", 
            width=350,
            height=40,
            font=ctk.CTkFont(size=14)
        )
        self.entry.pack(pady=10)

        # Frame para a pré-visualização (para dar uma borda elegante)
        self.preview_frame = ctk.CTkFrame(self, width=320, height=320, fg_color="transparent")
        self.preview_frame.pack(pady=20)
        self.preview_frame.pack_propagate(False)

        # Label onde o QR Code será exibido
        self.qr_label = ctk.CTkLabel(self.preview_frame, text="")
        self.qr_label.place(relx=0.5, rely=0.5, anchor="center")

        # Botão Salvar
        self.save_btn = ctk.CTkButton(
            self, 
            text="Salvar QR Code", 
            command=self.save_qr,
            width=200,
            height=45,
            font=ctk.CTkFont(size=15, weight="bold")
        )
        self.save_btn.pack(pady=10)

        # Label para mensagens de status (sucesso/erro)
        self.status_label = ctk.CTkLabel(self, text="", text_color="green", font=ctk.CTkFont(size=12))
        self.status_label.pack(pady=(0, 10))

    def generate_qr_realtime(self, *args):
        """Acionado automaticamente sempre que o texto do Entry muda."""
        data = self.input_text.get()
        self.generate_qr(data)
        # Limpa qualquer mensagem de status anterior
        self.status_label.configure(text="")

    def generate_qr(self, data):
        """Gera a imagem do QR Code e atualiza a interface."""
        # Se o campo estiver vazio, usamos um texto padrão invisível ou visível
        if not data:
            data = " " # Espaço em branco para gerar um QR code base

        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)

        # Gera o objeto do qrcode e extrai a imagem PIL nativa
        qr_img = qr.make_image(fill_color="black", back_color="white")
        pil_image = qr_img.get_image() 

        self.current_qr_image = pil_image

        # Converte para CTkImage para exibir no CustomTkinter
        ctk_image = ctk.CTkImage(light_image=pil_image, dark_image=pil_image, size=(300, 300))
        self.qr_label.configure(image=ctk_image)

    def save_qr(self):
        """Salva a imagem na pasta Documentos/QRCODE do usuário com o nome do conteúdo."""
        data = self.input_text.get().strip()
        
        if not data:
            self.status_label.configure(text="Digite algo para salvar!", text_color="red")
            return

        if self.current_qr_image is None:
            return

        try:
            # 1. Localiza a pasta Documentos do usuário
            documents_path = Path.home() / "Documents"
            qr_folder = documents_path / "QRCODE"
            qr_folder.mkdir(parents=True, exist_ok=True)

            # 2. Higieniza o texto para criar um nome de arquivo válido e seguro
            # Substitui caracteres não permitidos no Windows/Linux/Mac por "_"
            safe_name = re.sub(r'[\\/*?:"<>|]', "_", data)
            
            # Limita o tamanho do nome para evitar erros de caminho muito longo (máx 50 caracteres)
            safe_name = safe_name[:50]
            
            # Se o texto resultante ficar vazio (ex: se o usuário digitar apenas "*****")
            if not safe_name.strip('_'):
                safe_name = "qrcode_sem_nome"

            # 3. Define o nome do arquivo e o caminho completo
            filename = f"{safe_name}.png" 
            file_path = qr_folder / filename

            # 4. Salva a imagem
            self.current_qr_image.save(file_path)

            # Atualiza o status na interface
            self.status_label.configure(text=f"Salvo com sucesso em:\n{filename}", text_color="#2ecc71")

        except Exception as e:
            self.status_label.configure(text=f"Erro ao salvar: {str(e)}", text_color="red")

if __name__ == "__main__":
    app = QRCodeGeneratorApp()
    app.mainloop()
    