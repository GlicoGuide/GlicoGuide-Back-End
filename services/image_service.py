# não é chamado em lugar nenhum hoje — as fotos de refeição vão direto
# pro GPT-4o em base64 e são descartadas, nunca salvas em disco (ver LGPD.md).
# ficou aqui de um teste antigo, dá pra apagar se ninguém for usar

import os
from werkzeug.utils import secure_filename


def save_image(file, upload_folder):
    try:
        filename = secure_filename(file.filename)  # evita path traversal
        file_path = os.path.join(upload_folder, filename)
        if not os.path.exists(upload_folder):
            os.makedirs(upload_folder)

        file.save(file_path)
        return filename
    except Exception as e:
        print(f"Erro ao salvar a imagem: {e}")
        return None