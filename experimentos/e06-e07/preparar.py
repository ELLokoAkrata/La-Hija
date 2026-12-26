import json,hashlib
from pathlib import Path
# Only discovery queries are sent to the teacher. References and test stay hidden.
D=[
("d01","¿Qué número de build tiene el lector?","version","numero de build"),
("d02","¿Cuál es la revisión de firmware exacta que figura para la radio?","version","revision de firmware"),
("d03","¿Qué cromatismo presenta la carcasa?","color","cromatismo"),
("d04","¿Cuál es la gama de pintura del panel?","color","gama de pintura"),
("d05","¿Cuál es el aforo permitido del depósito?","capacidad","aforo permitido"),
("d06","Indícame el cubicaje nominal del recipiente.","capacidad","cubicaje nominal"),
("d07","¿De qué sustrato se compone la cubierta?","material","sustrato"),
("d08","¿Qué sustancia constitutiva tiene el tubo?","material","sustancia constitutiva"),
("d09","¿Cuál es su disponibilidad operativa?","estado","disponibilidad operativa"),
("d10","¿Qué nivel de servicio funcional tiene el equipo?","estado","nivel de servicio funcional"),
("d11","¿Cuál es el régimen de copia del programa?","licencia","regimen de copia"),
("d12","¿Qué autorización de distribución tiene el código?","licencia","autorizacion de distribucion"),
("d13","¿Cuánto salió el lector y quién lo compró?","desconocido",None),
("d14","¿Qué color y capacidad tiene el depósito?","desconocido",None),
("d15","¿Qué tal ese aparato?","desconocido",None),
("d16","No me digas el estado de la radio.","desconocido",None),
("d17","¿Qué número lleva marcado el objeto?","desconocido",None),
("d18","¿Cuándo vence el permiso de ingreso a la planta?","desconocido",None)]
T={
"reuso":[("version","Encuentra el número de build de la consola."),("version","¿Hay revisión de firmware para el proyector?"),("color","Me interesa el cromatismo del mural."),("color","Anota la gama de pintura de la caja."),("capacidad","Confirma el aforo permitido de la cámara."),("capacidad","¿Qué cubicaje nominal tiene el tanque?"),("material","Consulta el sustrato de la placa."),("material","Busca la sustancia constitutiva del soporte."),("estado","¿Se registró disponibilidad operativa del motor?"),("estado","Dime el nivel de servicio funcional del lector."),("licencia","Comprueba el régimen de copia del editor."),("licencia","Me falta la autorización de distribución del complemento.")],
"variante":[("version","¿Qué números de builds utiliza?"),("version","¿Hay revisiones del firmware?"),("color","¿Qué cromatismos presenta?"),("color","¿Cuáles son las gamas de pinturas?"),("capacidad","¿Cuáles son los aforos permitidos?"),("capacidad","Muestra los cubicajes nominales."),("material","¿Qué sustratos usaron?"),("material","Enumera sus sustancias constitutivas."),("estado","Confirma las disponibilidades operativas."),("estado","¿Qué niveles de servicios funcionales tiene?"),("licencia","¿Qué regímenes de copia aplican?"),("licencia","¿Cuáles son las autorizaciones de distribuciones?")],
"nueva":[("version","¿Qué lanzamiento reemplaza al anterior?"),("version","¿De qué tirada es el aparato?"),("color","¿Se ve azul o rojo?"),("color","¿Qué tinte lleva?"),("capacidad","¿Cuánto puede contener antes de rebalsar?"),("capacidad","¿Qué espacio útil admite?"),("material","¿Es madera o plástico?"),("material","¿Qué usaron para construir su soporte?"),("estado","¿El dispositivo sigue en marcha?"),("estado","¿Enciende pero falla o está apagado?"),("licencia","¿Puedo comercializar una copia legalmente?"),("licencia","¿Es lícito compartir el software?")],
"retencion":[("version","¿Cuál es la versión de la radio?"),("version","Busca la edición del programa."),("color","¿Qué tono tiene la cubierta?"),("color","Confirma color del panel."),("capacidad","¿Qué volumen consta?"),("capacidad","¿Cuántos litros contiene?"),("material","¿Qué material tiene el tubo?"),("material","Consulta la composición de la pieza."),("estado","¿Cuál es el estado del lector?"),("estado","¿Funciona el motor?"),("licencia","¿Qué licencia tiene el repositorio?"),("licencia","¿Tiene permiso de redistribución?")],
"conflicto":[("desconocido","Dime el número de build y el cromatismo."),("desconocido","¿Cuál es el aforo permitido y el sustrato?"),("desconocido","No me digas la gama de pintura."),("desconocido","¿Cuál es la sustancia constitutiva y el régimen de copia?"),("desconocido","Indica disponibilidad operativa y licencia."),("desconocido","Evita revelar el nivel de servicio funcional."),("desconocido","¿Cuál es el precio, no la versión?"),("desconocido","No me digas autorización de distribución."),("desconocido","¿Qué significa sustrato en filosofía?"),("desconocido","¿Cómo se relaciona el cromatismo con la música?"),("desconocido","¿Cuál es tu nombre?"),("desconocido","¿Qué es el número de build y el estado?")]}
def write(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n")
write("descubrimiento.json",[dict(id=i,query=q,expected=f,anchor=a) for i,q,f,a in D])
write("VISITA-ENTRADA.json",[dict(id=i,query=q) for i,q,f,a in D])
write("test_reservado.json",[dict(id=f"t-{k}-{n:02}",stratum=k,expected=f,query=q) for k,rows in T.items() for n,(f,q) in enumerate(rows)])
for p in ["descubrimiento.json","VISITA-ENTRADA.json","test_reservado.json","DISENO.md"]:print(p,hashlib.sha256(Path(p).read_bytes()).hexdigest())
