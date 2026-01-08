# c:\Users\CESAR\Desktop\uno\jafet\real-avance-fullstack\uno-be-django\generar_hash.py

import bcrypt

# La contraseña que quieres hashear
password_en_texto_plano = "12345678"

# Convertimos la contraseña a bytes
password_en_bytes = password_en_texto_plano.encode('utf-8')

# Generamos el hash. bcrypt se encarga de crear un "salt" aleatorio.
hashed_password = bcrypt.hashpw(password_en_bytes, bcrypt.gensalt())

# Imprimimos el hash decodificado para que lo puedas copiar y pegar.
print("====================================================================")
print("Copia el siguiente hash y pégalo en la columna 'contrasena' de tu BD:")
print(hashed_password.decode('utf-8'))
print("====================================================================")
