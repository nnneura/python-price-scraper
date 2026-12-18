import re #libreria para expresiones regulares
import json #esta librería es la que se una como respaldo por si el request viene en json
import getpass #este módulo es para pedir la contraseña al usuario sin que se muestre en pantalla
import hashlib #la usamos para encriptar en sha256
import secrets #es una librería con un generador aleatorio mejor que random
import string #nos da acceso a constantes con las que armar la contraseña segura
import requests #nos permite traer el html de la página
from bs4 import BeautifulSoup #lo utilizamos para recorrer el html que traemos con requests

URL = "https://www.walmart.co.cr/tableta-honor-pad-x7-wi-fi-de-87-pulgadas-gris-4138384/p"
#generamos una contraseña random utilizando string y secrets
def crearContraseña(largo=12):
    caracteres = string.ascii_letters + string.digits + "!@#$%&*" #permitimos mayus, minus, num y símbolos, esta variedad nos da una contraseña más segura
    return "".join(secrets.choice(caracteres) for _ in range(largo)) #por cada espacio vacío se elige un caracter al azar, con el _ descartamos la variable del loop, que generalmente es i, ya que no la necesitamos
#el join nos junta todos los caracteres en un solo trozo de texto o "string"

# usamos el regex para validar que el correo que ingresa el usuario sea válido, en este caso solo admitimos correos de la u
def usuarioValido(usuario):
    return re.fullmatch(r"[A-Za-z]+@myfide\.com", usuario) is not None
#el patrón nos permite letras en mayus y minus solamente, evitando números, espacios, etc
#después se establece el texto fijo de myfide, la barra antes del .com es para que se detecte bien el punto
#el fullmatch nos obliga a que se respete el patron, el is not none nos permite convertir el resultado en true o false dependiendo de si encaja con el regex

# inicio de sesion usando getpass
def iniciarSesion(contraseñaGenerada):
    usuario = input("Usuario (nombre@myfide.com): ").strip() #leemos el input del user, lo guardamos y le quitamos los espacios al inicio y al final con el strip
    if not usuarioValido(usuario): #usamos el regex que creamos para evaluar si el usuario es valido
        print("El usuario debe ser solo letras seguido de @myfide.com")
        return False
#pedimos la contraseña usando getpass para no mostrar lo que se escribe
    clave = getpass.getpass("Contraseña: ")
    if clave == contraseñaGenerada: #comparamos con la contraseña random de crearContraseña
        print("Contraseña correcta, bienvenido")
        return True

    print("Contraseña incorrecta.")
    return False

#encriptación de contraseñas usando getpass y hashlib, utilizamos sha256
def encriptarContraseña():
    clave = getpass.getpass("Contraseña a encriptar: ") #pide la contrasña a encriptar con getpass
    hash_clave = hashlib.sha256(clave.encode("utf-8")).hexdigest() #el encode pasa el texto a bytes, sha256 saca el hash, hexidigest nos lo da como hezadecimal
    print(f"Contraseña encriptada en SHA-256: {hash_clave}") #se le muestra la contraseña encriptada al usuario


#parte de webscrapping
def convertirPrecio(texto):
    #limpiamos o "stripeamos" el precio para quedar con el número plano
    return int(re.sub(r"[^\d]", "", texto))


def scraping():
    #headers por defecto de la web
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
        ),
        "Accept-Language": "es-CR,es;q=0.9",
    }
#hacemos la solicitud http
    try:
        respuesta = requests.get(URL, headers=headers, timeout=15)
    except requests.RequestException as e:
        print(f"Error de conexión: {e}")
        return #si falla salimos y volvemos al menu

    if respuesta.status_code != 200: #evaluamos que el codigo sea 200 (exitoso)
        print(f"Error en la solicitud: código {respuesta.status_code}")
        return
#agarramos el html y se lo damos a bs4 para que lo organice
    soup = BeautifulSoup(respuesta.text, "html.parser")

    #nombre del producto
    nombre = None #si no está el producto, queda en none
    h1 = soup.find("h1") #el nombre está en h1, lo traemos
    if h1:
        nombre = h1.get_text(strip=True)#sacamos solo el texto del producto
    if not nombre:
        # respaldo por si no se encuentra el h1, buscamos en el JSON que se suele incluir en estas páginas 
        # (investigando en internet topé con que páginas como la de walmart suelen incluir esto en buscadores, por eso decidí implementarlo)
        #utilizando la libreria de JSON con la que ya había interactuado antes
        for script in soup.find_all("script", type="application/ld+json"):
            try:
                datos = json.loads(script.string) #convertimos el contenido en un diccionario de python
            except (TypeError, ValueError):
                continue #si hay algún fallo, omitimos y pasamos al siguiente 
            if isinstance(datos, dict) and datos.get("@type") == "Product": #solo nos interesa "product"
                nombre = datos.get("name")
                break #si lo encontramos, terminamos el ciclo

    #Precios y descuento 
    texto = soup.get_text(" ", strip=True) #tomamos todo el  texto de la pagina para buscar usando regex
    precios = re.findall(r"₡\s?[\d\.]+", texto) #busca todos los precios con montos en colones que aparezcan

    precio_oferta = None
    precio_normal = None
    if len(precios) >= 2:
        precio_normal = convertirPrecio(precios[0])#el primer precio es el precio regular
        precio_oferta = convertirPrecio(precios[1])#el otro precio es el precio de la oferta
    elif len(precios) == 1:
        precio_oferta = convertirPrecio(precios[0])#en caso de que solo se encuentre un precio, asumimos que no hay oferta y que ese es el precio activo

    # porcentaje de descuento con regex sobre el texto
    descuento = None
    #esta expresión busca el texto con el % de descuento que hay en la página
    #permite un paréntesis, un espacio opcional, uno o dos números y el símbolo %
    m = re.search(r"-\s*(\d{1,2})\s*%", texto) 
    if m:
        descuento = int(m.group(1)) #group 1 se refiere a lo que capturó nuestro paréntesis
    elif precio_normal and precio_oferta:
        descuento = round((precio_normal - precio_oferta) / precio_normal * 100) #si la página no nos da el porcentaje, hacemos el cálculo nosotros

    print("\n||||||||||||| Resultados del scraping |||||||||||||||||||") 
    #a partir de acá solo se le da formato básico a los datos mostrados, adaptado a nuestro país
    print(f"Producto: {nombre}")
    print(f"Precio normal: ₡{precio_normal:,}".replace(",", ".") if precio_normal else "Precio normal: no encontrado")
    print(f"Precio de oferta: ₡{precio_oferta:,}".replace(",", ".") if precio_oferta else "Precio de oferta: no encontrado") 
    print(f"Descuento: {descuento}%" if descuento is not None else "Descuento: no encontrado")


#menú principal
def menu():
    while True: #bucle para el menú
        #imprimimos las opciones en la consola
        print("\n||||||||||||||||||| menú principal ||||||||||||||||||||")
        print("1- Encriptar password")
        print("2- Scraping")
        print("3- Salida del sistema")
        #input del usuario, de acuerdo al input llamamos a la función requerida
        opcion = input("Opción: ").strip()

        if opcion == "1":
            encriptarContraseña()
        elif opcion == "2":
            scraping()
        elif opcion == "3":
            print("Hasta pronto.")
            break
        else:
            print("Opción inválida.")

#programa principal que contiene todo, incluyendo el inicio de sesión
def main():
    contraseña = crearContraseña()
    # Se muestra para poder compararla en el login (requisito del caso)
    print(f"Contraseña generada: {contraseña}")

    if iniciarSesion(contraseña):
        menu()

#esta es una buena práctica que aprendí previamente, ya que permite que el código se ejecute solo si se llama directamente, y no si se importa como módulo
if __name__ == "__main__":
    main()