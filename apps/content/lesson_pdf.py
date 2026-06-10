"""
v3.41: PDF lesson-guide generator. Renders a downloadable companion PDF
that a learner can keep alongside the on-screen lesson. Visual style
mirrors `design_rules.md` (slate-900 header band, brand-blue accents,
accent-orange CTA chip, Helvetica typography close to the site's
Tailwind sans stack).

v3.43: visual upgrade. Every section now opens with a numbered chip on
its left, numbered steps render with circular step badges, callouts
get a glyph-coded icon chip per intent (idea/warning/help/template),
sections are separated by a thin brand divider, and the page ends with
a "Resumen visual" recap card before the recap and CTA bands. No
em-dash characters anywhere in either the renderer code or the curated
lesson content (brand convention).

Public entrypoint:
    render_lesson_guide_pdf(lesson) -> bytes

The function is designed so each lesson's PDF content lives in a
`_LESSON_GUIDE_CONTENT` dict keyed by `lesson.number`. v3.41 shipped
Lesson 1; v3.42 added Lesson 2; v3.43 adds Lesson 3 plus the visual
upgrade. New lessons drop in as new dict entries without touching
rendering code.
"""
import io
import os

from django.conf import settings

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    KeepTogether, Flowable,
)
from reportlab.graphics.shapes import (
    Drawing, Circle, Rect, String, PolyLine, Polygon,
)


# Brand colors mirror the Tailwind tokens used across the site so the PDF
# reads as the same brand. (Exact same palette used by proposal_pdf.py.)
BRAND_600 = colors.HexColor('#2563eb')
BRAND_700 = colors.HexColor('#1d4ed8')
BRAND_900 = colors.HexColor('#1e3a8a')
BRAND_50 = colors.HexColor('#eff6ff')
BRAND_100 = colors.HexColor('#dbeafe')
BRAND_200 = colors.HexColor('#bfdbfe')
ACCENT_500 = colors.HexColor('#f97316')
ACCENT_600 = colors.HexColor('#ea580c')
ACCENT_50 = colors.HexColor('#fff7ed')
ACCENT_100 = colors.HexColor('#ffedd5')
ACCENT_700 = colors.HexColor('#c2410c')
PURPLE_500 = colors.HexColor('#a855f7')
PURPLE_50 = colors.HexColor('#faf5ff')
PURPLE_700 = colors.HexColor('#7e22ce')
SLATE_900 = colors.HexColor('#0f172a')
SLATE_800 = colors.HexColor('#1e293b')
SLATE_700 = colors.HexColor('#334155')
SLATE_600 = colors.HexColor('#475569')
SLATE_500 = colors.HexColor('#64748b')
SLATE_400 = colors.HexColor('#94a3b8')
SLATE_300 = colors.HexColor('#cbd5e1')
SLATE_200 = colors.HexColor('#e2e8f0')
SLATE_100 = colors.HexColor('#f1f5f9')
SLATE_50 = colors.HexColor('#f8fafc')
GREEN_600 = colors.HexColor('#16a34a')
WHITE = colors.white


# Curated guide content. Keyed by lesson.number. v3.41 ships Lesson 1 only.
# When a lesson's number is not in this dict, the view returns 404 so we
# never serve an empty / placeholder PDF.
_LESSON_GUIDE_CONTENT = {
    1: {
        'eyebrow': 'Lección 01 · Fundamentos',
        'title': 'Introducción a los Asistentes de IA',
        'subtitle': (
            'Aprende cómo usar ChatGPT, Claude y Gemini para construir '
            'soluciones reales sin experiencia previa en programación.'
        ),
        'duration_min': 30,
        'level': 'Principiante · Sin requisitos previos',
        'objectives': [
            'Entender qué es la inteligencia artificial y cómo "piensa" un asistente.',
            'Conocer los tres asistentes de IA más usados: ChatGPT, Claude y Gemini.',
            'Aprender qué es un prompt y cómo escribir uno que produzca buenos resultados.',
            'Identificar las tareas que puedes automatizar con IA desde hoy mismo.',
        ],
        'sections': [
            {
                'h': '1. ¿Qué es la Inteligencia Artificial?',
                'body': (
                    'La inteligencia artificial (IA) es una tecnología que entiende '
                    'lenguaje natural (el mismo español que tú y yo usamos) y '
                    'genera respuestas, código, textos o ideas a partir de él. '
                    'No necesitas hablar "como programador": le explicas qué '
                    'quieres en tus propias palabras y la IA traduce eso a una '
                    'solución concreta.'
                ),
                'callout': {
                    'label': 'IDEA CLAVE',
                    'text': (
                        'La IA es tu aliada de productividad. Tu trabajo es '
                        'describir el problema con claridad; el trabajo de la IA '
                        'es construir la solución.'
                    ),
                },
            },
            {
                'h': '2. Los 3 Asistentes que Usarás',
                'body': (
                    'Cada asistente tiene una personalidad y fortalezas distintas. '
                    'Aprenderás a usar los tres porque cada uno destaca en algo '
                    'diferente:'
                ),
                'cards': [
                    {
                        'name': 'ChatGPT',
                        'maker': 'OpenAI',
                        'desc': 'Conversacional e intuitivo. Excelente para arrancar ideas y explicar conceptos paso a paso.',
                    },
                    {
                        'name': 'Claude',
                        'maker': 'Anthropic',
                        'desc': 'Código limpio y respuestas largas. Mejor para escribir, depurar y razonar sobre proyectos completos.',
                    },
                    {
                        'name': 'Gemini',
                        'maker': 'Google',
                        'desc': 'Integrado al ecosistema Google. Útil cuando trabajas con Docs, Sheets, Gmail o Drive.',
                    },
                ],
            },
            {
                'h': '3. ¿Qué es un Prompt?',
                'body': (
                    'Un prompt es el mensaje que le escribes a la IA. Es la '
                    'diferencia entre obtener un resultado mediocre y uno que '
                    'puedes usar el mismo día. Un buen prompt tiene cuatro partes:'
                ),
                'numbered': [
                    ('Contexto', 'Quién eres y para qué necesitas la solución.'),
                    ('Tarea', 'Qué quieres exactamente que la IA haga.'),
                    ('Formato', 'Cómo quieres recibir la respuesta (código, lista, paso a paso, tabla).'),
                    ('Restricciones', 'Lo que NO debe hacer o los límites que debe respetar.'),
                ],
                'callout': {
                    'label': 'PLANTILLA DE PROMPT',
                    'text': (
                        'Soy [tu rol]. Necesito [qué quieres]. Dame la respuesta '
                        'en formato [cómo la quieres]. No incluyas [lo que NO '
                        'quieres].'
                    ),
                },
            },
            {
                'h': '4. Lo que vas a construir con IA',
                'body': (
                    'En las próximas lecciones aprenderás a usar prompts bien '
                    'escritos para crear cosas reales que puedes usar, regalar '
                    'o presumir desde la primera semana:'
                ),
                'bullets': [
                    'Dashboards interactivos para visualizar tus datos.',
                    'Páginas web, portafolios profesionales y catálogos para WhatsApp.',
                    'Automatizaciones de correos, reportes y tareas repetitivas.',
                    'Recetarios familiares, invitaciones digitales y mini-proyectos personales.',
                ],
            },
        ],
        'three_steps': [
            ('Describe tu idea', 'En español, con tus palabras.'),
            ('La IA construye', 'Te entrega código, texto o diseño listo.'),
            ('Tú la usas', 'Lo abres, lo descargas, lo presumes o lo regalas.'),
        ],
        'quick_reference': [
            'La IA entiende español, sin necesidad de "hablar como programador".',
            'ChatGPT arranca ideas, Claude escribe código limpio, Gemini integra Google.',
            'Un buen prompt tiene cuatro partes: contexto, tarea, formato y restricciones.',
            'Tu plantilla base: Soy [rol]. Necesito [qué]. Dame formato [cómo]. No incluyas [qué].',
        ],
        'next_step': (
            'Abre el Asistente de IA dentro de la lección y pídele que te '
            'explique con tus palabras qué hace cada uno de los tres '
            'asistentes. Es tu primera práctica real.'
        ),
    },
    # v3.42: Lesson 2 guide. Mirrors the visual structure of Lesson 1 so the
    # PDF library reads as one consistent series.
    2: {
        'eyebrow': 'Lección 02 · Fundamentos',
        'title': 'Configurar Entorno de Programación',
        'subtitle': (
            'Instala Python y Visual Studio Code en tu computadora para '
            'ejecutar el código que los asistentes de IA generan.'
        ),
        'duration_min': 45,
        'level': 'Principiante · Solo se hace una vez',
        'objectives': [
            'Entender qué es la terminal y cómo usarla sin miedo.',
            'Instalar Python en Windows o Mac paso a paso, con la casilla "Add Python to PATH" marcada.',
            'Instalar Visual Studio Code y las extensiones esenciales para Python.',
            'Crear y ejecutar tu primer archivo .py para confirmar que todo quedó listo.',
        ],
        'sections': [
            {
                'h': '1. La terminal: tu nueva mejor amiga',
                'body': (
                    'La terminal (también llamada consola o línea de comandos) '
                    'es una ventana de texto donde le das instrucciones directas '
                    'a tu computadora. Cada sistema operativo tiene la suya: en '
                    'Windows se llama "PowerShell" o "CMD"; en Mac se llama '
                    '"Terminal". Da miedo al principio porque no tiene botones, '
                    'pero en realidad es solo escribir y presionar Enter.'
                ),
                'callout': {
                    'label': 'IDEA CLAVE',
                    'text': (
                        'La terminal no es para "hackers". Es la forma más '
                        'directa de hablar con tu computadora. La usarás para '
                        'verificar instalaciones, correr tus programas y '
                        'pedirle a la IA que te ayude con errores.'
                    ),
                },
            },
            {
                'h': '2. Instalar Python (paso por paso)',
                'body': (
                    'Python es el lenguaje en el que está escrito casi todo el '
                    'código que la IA genera. Sin Python instalado, no hay nada '
                    'que ejecutar. La instalación es gratuita y se hace una sola '
                    'vez.'
                ),
                'numbered': [
                    ('Ve a python.org/downloads', 'Descarga la versión más reciente para tu sistema operativo.'),
                    ('Abre el instalador', 'Hazle doble clic al archivo descargado.'),
                    ('Marca "Add Python to PATH"', 'Es la casilla CRÍTICA al inicio del instalador. Sin esta marca, nada funcionará después.'),
                    ('Haz clic en "Install Now"', 'Espera a que el instalador termine. No cierres la ventana antes de tiempo.'),
                    ('Verifica en la terminal', 'Escribe "python --version" y presiona Enter. Si ves un número de versión, quedó listo.'),
                ],
                'callout': {
                    'label': 'MUY IMPORTANTE',
                    'text': (
                        'Si olvidas marcar "Add Python to PATH", la terminal '
                        'no encontrará Python y tendrás que reinstalarlo. '
                        'Tómate 5 segundos extra para revisar esa casilla.'
                    ),
                },
            },
            {
                'h': '3. Visual Studio Code: tu editor',
                'body': (
                    'Visual Studio Code (VS Code) es el editor donde vas a '
                    'pegar el código que la IA te entregue, modificarlo y '
                    'ejecutarlo. Es gratuito, ligero y el favorito de la '
                    'mayoría de profesionales. Después de instalarlo, agrega '
                    'estas extensiones:'
                ),
                'bullets': [
                    'Python (la oficial de Microsoft): da resaltado de sintaxis y autocompletado.',
                    'Pylance: hace que el editor entienda tu código en tiempo real.',
                    'Code Runner: te deja correr el archivo con un solo botón.',
                    'Spanish Language Pack (opcional): traduce la interfaz al español.',
                ],
            },
            {
                'h': '4. Tu primer archivo .py',
                'body': (
                    'El flujo completo desde la IA hasta ejecutar código es '
                    'sencillo. Vas a repetirlo cientos de veces durante el curso:'
                ),
                'numbered': [
                    ('Pídele a la IA un programa', 'Por ejemplo: "Hazme un script de Python que imprima Hola Mundo".'),
                    ('Copia el código que te dé', 'Selecciónalo y cópialo con Ctrl+C (Cmd+C en Mac).'),
                    ('Crea un archivo .py en VS Code', 'Archivo nuevo, guárdalo como "hola.py" en una carpeta de tu elección.'),
                    ('Pega el código y guarda', 'Ctrl+V para pegar, Ctrl+S para guardar.'),
                    ('Ejecuta desde la terminal', 'Abre la terminal en VS Code, escribe "python hola.py" y presiona Enter.'),
                ],
                'callout': {
                    'label': 'SI ALGO FALLA',
                    'text': (
                        'No te frustres. Copia el mensaje de error completo, '
                        'pégaselo a la IA y dile: "Soy principiante, este error '
                        'apareció al ejecutar mi código, dime cómo arreglarlo '
                        'paso a paso". La IA es tu copiloto, no solo para '
                        'generar código.'
                    ),
                },
            },
        ],
        'three_steps': [
            ('Describe tu idea', 'En español, con tus palabras.'),
            ('La IA construye', 'Te entrega código listo para copiar.'),
            ('Tú lo ejecutas', 'Lo pegas en VS Code, lo guardas y lo corres en tu terminal.'),
        ],
        'quick_reference': [
            'La terminal es solo una ventana de texto; no es para "hackers".',
            'CRÍTICO: marca "Add Python to PATH" en el instalador.',
            'VS Code más las extensiones Python y Pylance son tu editor base.',
            'Comando para verificar todo: python --version en la terminal.',
            'Si algo falla, copia el error completo y pásaselo al asistente de IA.',
        ],
        'next_step': (
            'Verifica que tienes Python y VS Code instalados, luego crea tu '
            'primer archivo "hola.py" con la ayuda del Asistente de IA. Si '
            'aparece un error, pégaselo al asistente y déjate guiar paso a '
            'paso. Ese es tu primer logro real en el curso.'
        ),
    },
    # v3.43: Lesson 3 guide. Same dict shape as Lessons 1 and 2; no renderer
    # or view code changes were needed to support it (the architecture
    # promised in v3.41 keeps holding up).
    3: {
        'eyebrow': 'Lección 03 · Fundamentos',
        'title': 'Tu Primer Script con IA',
        'subtitle': (
            'Domina el arte de pedirle código a la IA y construye tu primer '
            'programa útil de principio a fin.'
        ),
        'duration_min': 45,
        'level': 'Principiante con Python instalado',
        'objectives': [
            'Usar la fórmula CEFC (Contexto, Especifica, Formato, Cierre) para escribir prompts efectivos.',
            'Ejecutar tu primer script de Python y entender el flujo input, lógica, output.',
            'Iterar con la IA cuando el código no funciona, sin frustrarte por el primer error.',
            'Guardar tus mejores prompts como plantillas reutilizables.',
        ],
        'sections': [
            {
                'h': '1. La fórmula CEFC para prompts',
                'body': (
                    'Un prompt mediocre te da código mediocre. Un prompt claro te '
                    'da algo que funciona al primer intento. La fórmula CEFC es la '
                    'que vamos a usar todo el curso porque ordena tu mente antes '
                    'de escribir:'
                ),
                'numbered': [
                    ('Contexto', 'Quién eres y para qué necesitas el código.'),
                    ('Especifica', 'Qué quieres exactamente que el programa haga.'),
                    ('Formato', 'En qué lenguaje, con qué estructura, con qué nombre de variables.'),
                    ('Cierre', 'Restricciones, ejemplos de entrada y salida, y qué evitar.'),
                ],
                'callout': {
                    'label': 'PLANTILLA CEFC',
                    'text': (
                        'Soy [rol]. Quiero un programa en [lenguaje] que [tarea]. '
                        'Devuélvelo como [archivo o bloque de código] con comentarios '
                        'en español. No uses librerías externas. Dame un ejemplo de uso.'
                    ),
                },
            },
            {
                'h': '2. El flujo de un programa Python',
                'body': (
                    'Casi todo programa que la IA te dé sigue el mismo patrón. '
                    'Reconocerlo te quita el miedo a ver código nuevo:'
                ),
                'numbered': [
                    ('Input', 'El programa recibe algo: un texto, un número, un archivo o un click.'),
                    ('Lógica', 'Hace algo con esa entrada: la suma, la limpia, la transforma, la valida.'),
                    ('Output', 'Devuelve un resultado: imprime en pantalla, guarda un archivo, envía un correo.'),
                ],
                'callout': {
                    'label': 'IDEA CLAVE',
                    'text': (
                        'Cuando algo no funcione, piensa en cuál de los tres pasos '
                        'está fallando. La IA puede arreglarlo si tú le señalas '
                        'dónde está el problema.'
                    ),
                },
            },
            {
                'h': '3. Iterar cuando el código falla',
                'body': (
                    'Tu código va a fallar. Va a pasar. Lo importante es que la '
                    'iteración con IA es rapidísima cuando sabes qué decirle. '
                    'Sigue estos pasos cada vez que veas un error:'
                ),
                'numbered': [
                    ('Copia el error completo', 'No resumas. Pega todo el mensaje, incluso las líneas largas y los números.'),
                    ('Cuenta el contexto', 'Di qué estabas tratando de hacer y qué esperabas ver.'),
                    ('Pide una explicación primero', 'Pregunta "¿por qué pasa esto?" antes de pedir el arreglo.'),
                    ('Pide el código corregido', 'Que te dé el archivo completo, no solo la línea cambiada.'),
                    ('Vuelve a ejecutar y verifica', 'Si funciona, anota la lección. Si no, repite con la nueva información.'),
                ],
                'callout': {
                    'label': 'TIP DE ORO',
                    'text': (
                        'Cada error que arreglas te enseña algo. Después de tres o '
                        'cuatro lecciones vas a reconocer los mismos errores a la '
                        'primera y los arreglarás antes de preguntarle a la IA.'
                    ),
                },
            },
            {
                'h': '4. Tu biblioteca de prompts',
                'body': (
                    'Los buenos prompts se guardan. Crea un archivo de texto donde '
                    'pegues los prompts que ya te funcionaron. La próxima vez que '
                    'necesites algo similar, no empiezas de cero:'
                ),
                'bullets': [
                    'Prompt para limpiar datos de Excel.',
                    'Prompt para resumir un texto largo en bullet points.',
                    'Prompt para convertir una imagen en HTML.',
                    'Prompt para escribir correos profesionales en distintos tonos.',
                    'Prompt para depurar un script con tu lenguaje técnico mínimo.',
                ],
            },
        ],
        'three_steps': [
            ('Describe tu idea', 'Usa CEFC para mantener el prompt ordenado.'),
            ('La IA construye', 'Genera código limpio, listo para copiar y pegar.'),
            ('Tú lo iteras', 'Si falla, le pasas el error y obtienes la corrección.'),
        ],
        'quick_reference': [
            'CEFC: Contexto, Especifica, Formato, Cierre. En ese orden.',
            'Todo programa es Input, Lógica, Output. Identifica cuál falla.',
            'Cuando aparezca un error, copia el mensaje COMPLETO antes de pedir ayuda.',
            'Guarda tus mejores prompts en un archivo para reutilizarlos.',
        ],
        'next_step': (
            'Pídele al Asistente de IA un script de Python que te calcule el '
            'IVA de una compra. Ejecútalo en VS Code. Si falla, sigue los 5 '
            'pasos de iteración. Cuando funcione, guarda tu prompt como plantilla.'
        ),
    },
    # v3.44: Lessons 4-8. Each new entry uses the exact same dict shape as
    # Lessons 1-3, so the v3.43 icon library + renderer apply automatically.
    # Zero changes to renderer, view, URL, or template.
    4: {
        'eyebrow': 'Lección 04 · Fundamentos',
        'title': 'Entendiendo el Código',
        'subtitle': (
            'Aprende a leer y modificar el código que la IA te entrega, sin '
            'tener que ser programador profesional.'
        ),
        'duration_min': 50,
        'level': 'Principiante con Python y VS Code instalados',
        'objectives': [
            'Reconocer las partes básicas de un script de Python sin sentirte abrumado.',
            'Entender variables, tipos de datos, condicionales y bucles con analogías cotidianas.',
            'Leer el código que la IA genera y saber qué hace cada línea.',
            'Modificar valores y condiciones para adaptar un programa a tu caso.',
        ],
        'sections': [
            {
                'h': '1. Comentarios: el espacio para humanos',
                'body': (
                    'Los comentarios empiezan con # y Python los ignora completamente. '
                    'Son notas para ti y para quien lea tu código después. Cuando la IA '
                    'te dé un script, los comentarios te van a guiar para entender qué '
                    'hace cada bloque sin tener que adivinarlo.'
                ),
                'callout': {
                    'label': 'TIP DE LECTURA',
                    'text': (
                        'Cuando recibas código sin comentarios, pídele a la IA: '
                        '"Agrega un comentario antes de cada línea explicando qué hace '
                        'en español sencillo". Tu código pasa de ser misterio a ser '
                        'manual.'
                    ),
                },
            },
            {
                'h': '2. Variables: cajas con etiqueta',
                'body': (
                    'Una variable es una caja a la que le pones un nombre y guardas '
                    'algo dentro. La forma básica es nombre = valor. Por ejemplo: '
                    'precio = 100, nombre_cliente = "Ana", activo = True.'
                ),
                'numbered': [
                    ('Usa nombres descriptivos', 'precio_iva mejor que x o tmp.'),
                    ('Minúsculas y guion bajo', 'nombre_completo, no NombreCompleto.'),
                    ('Sin acentos ni espacios', 'codigo_postal, no código postal.'),
                    ('Empieza con letra', 'lista_clientes, no 1_lista.'),
                ],
            },
            {
                'h': '3. Tipos de datos básicos',
                'body': (
                    'Una variable puede guardar varios tipos de cosas. Reconocer los '
                    'cinco básicos te ayuda a entender por qué a veces el código te '
                    'pide convertir uno en otro:'
                ),
                'bullets': [
                    'Texto (str): "Hola", "ana@yocode.mx", entre comillas.',
                    'Entero (int): 1, 42, -7, sin comillas y sin decimales.',
                    'Decimal (float): 3.14, 99.99, con punto, no coma.',
                    'Lista (list): [1, 2, 3] o ["a", "b"], elementos entre corchetes.',
                    'Diccionario (dict): {"nombre": "Ana", "edad": 30}, llave a valor.',
                ],
                'callout': {
                    'label': 'IDEA CLAVE',
                    'text': (
                        'Si Python se queja con TypeError es casi siempre porque '
                        'estás mezclando tipos (por ejemplo, sumar "5" + 5). El error '
                        'te dice exactamente qué dos tipos chocaron.'
                    ),
                },
            },
            {
                'h': '4. Decisiones y repeticiones',
                'body': (
                    'Casi cualquier programa hace solo dos cosas más allá de guardar '
                    'datos: toma decisiones (si pasa esto, haz aquello) y repite '
                    'acciones (haz esto N veces o mientras se cumpla algo).'
                ),
                'numbered': [
                    ('if / elif / else', 'Toma una decisión basada en una condición.'),
                    ('for', 'Repite un bloque una cantidad fija de veces (por cada item de una lista).'),
                    ('while', 'Repite mientras se cumpla una condición; útil para esperar entrada del usuario.'),
                ],
                'callout': {
                    'label': 'RECUERDA',
                    'text': (
                        'La indentación (los espacios al inicio de la línea) le dice '
                        'a Python qué líneas pertenecen a un bloque. Si Python se queja '
                        'con IndentationError, revisa que cada bloque tenga el mismo '
                        'sangrado.'
                    ),
                },
            },
        ],
        'three_steps': [
            ('Lees el código', 'Reconoces comentarios, variables, decisiones y bucles.'),
            ('Preguntas a la IA', 'Pídele que explique línea por línea lo que no entiendas.'),
            ('Modificas valores', 'Cambia un dato y ejecuta de nuevo para confirmar.'),
        ],
        'quick_reference': [
            'Los comentarios empiezan con #, Python los ignora.',
            'Variable = caja con etiqueta: nombre = valor.',
            'Los 5 tipos básicos: str, int, float, list, dict.',
            'if/elif/else toma decisiones; for y while repiten acciones.',
            'Cuando no entiendas, pide a la IA que comente línea por línea.',
        ],
        'next_step': (
            'Toma un script que la IA te haya entregado en una lección pasada '
            'y pídele que lo explique línea por línea. Después modifica una '
            'variable y ejecuta de nuevo para confirmar que entendiste el cambio.'
        ),
    },
    5: {
        'eyebrow': 'Lección 05 · Fundamentos',
        'title': 'Depuración con IA',
        'subtitle': (
            'Encuentra y corrige errores en tu código usando asistentes de IA '
            'como tu herramienta principal de depuración.'
        ),
        'duration_min': 40,
        'level': 'Principiante con Python instalado',
        'objectives': [
            'Identificar los 5 tipos de errores más comunes en Python.',
            'Leer un traceback completo sin asustarte y saber dónde mirar primero.',
            'Usar la IA con el prompt correcto para arreglar errores rapidísimo.',
            'Detectar errores lógicos (los que Python no marca pero hacen que tu programa dé un resultado equivocado).',
        ],
        'sections': [
            {
                'h': '1. Los 5 errores más comunes',
                'body': (
                    'No todos los errores son iguales. Reconocer el tipo te dice por '
                    'dónde atacar el problema:'
                ),
                'bullets': [
                    'SyntaxError: escribiste algo que Python no entiende (un paréntesis sin cerrar, dos puntos olvidados).',
                    'NameError: usaste una variable que no existe (suele ser un typo o orden de líneas).',
                    'TypeError: mezclaste tipos incompatibles (sumar "5" + 5 sin convertir).',
                    'IndexError: pediste un elemento que no existe en una lista (la posición 10 cuando solo hay 5).',
                    'ValueError: el dato es del tipo correcto pero no tiene un valor válido (intentar convertir "hola" a número).',
                ],
            },
            {
                'h': '2. Leer un traceback de Python',
                'body': (
                    'Cuando Python encuentra un error, te imprime un traceback. Da '
                    'miedo porque ocupa varias líneas, pero solo necesitas leer dos '
                    'partes:'
                ),
                'numbered': [
                    ('Primero, la última línea', 'Te dice el TIPO de error y un mensaje corto. Es el resumen.'),
                    ('Después, la línea con tu archivo', 'Te dice el número de línea exacto donde Python se detuvo. Ahí está el problema.'),
                    ('Lo demás es ruido', 'Las llamadas internas de Python; rara vez te aportan algo.'),
                ],
                'callout': {
                    'label': 'IDEA CLAVE',
                    'text': (
                        'El traceback NO te dice por qué pasa el error, te dice DÓNDE '
                        'pasa. El por qué se lo preguntas a la IA pegando el traceback '
                        'completo.'
                    ),
                },
            },
            {
                'h': '3. Flujo de depuración con IA',
                'body': (
                    'Este es el flujo que te va a sacar de cualquier error en menos '
                    'de 5 minutos cuando lo dominas:'
                ),
                'numbered': [
                    ('Copia el traceback completo', 'No resumas, no edites. Cópialo todo.'),
                    ('Da contexto', 'Di qué intentabas hacer y qué esperabas ver.'),
                    ('Pide explicación primero', 'Pregunta por qué pasa el error antes de pedir la corrección.'),
                    ('Pide el código corregido completo', 'Que te dé el archivo entero, no solo el fragmento.'),
                    ('Verifica ejecutando', 'Corre el código corregido. Si funciona, anota la lección.'),
                ],
            },
            {
                'h': '4. Print debugging para errores lógicos',
                'body': (
                    'A veces el programa no falla pero el resultado está mal: te da '
                    '0 cuando debería dar 100, o devuelve un texto vacío. Eso es un '
                    'error lógico y Python no lo va a marcar por ti.'
                ),
                'bullets': [
                    'Pon print() antes de cada cálculo importante para ver qué valor tiene cada variable.',
                    'Imprime el tipo con print(type(x)) cuando sospeches que es int en vez de str.',
                    'En bucles, imprime la variable de iteración para confirmar que recorre lo que esperas.',
                ],
                'callout': {
                    'label': 'TIP DE ORO',
                    'text': (
                        'Cuando el código corre pero da mal el resultado, copia el '
                        'código entero, los datos de entrada y el resultado esperado, '
                        'y dile a la IA: "Esto da X pero debería dar Y, ¿dónde está '
                        'el error lógico?".'
                    ),
                },
            },
        ],
        'three_steps': [
            ('Aparece el error', 'Python te muestra un traceback con el tipo de error.'),
            ('Se lo pasas a la IA', 'Copia completo, pides explicación, luego corrección.'),
            ('Verificas la corrección', 'Ejecutas, si funciona anotas la lección.'),
        ],
        'quick_reference': [
            'SyntaxError: lo que escribiste no es Python válido.',
            'NameError: la variable no existe (revisa typos).',
            'TypeError: mezclaste tipos, casi siempre str con int.',
            'IndexError: pediste posición que no existe en la lista.',
            'Copia el traceback COMPLETO antes de pedir ayuda a la IA.',
        ],
        'next_step': (
            'Toma un script que esté fallando o introduce un error a propósito '
            'en uno que funciona. Aplica los 5 pasos del flujo de depuración. '
            'Cada error que arreglas te enseña un patrón que vas a reconocer la próxima vez.'
        ),
    },
    6: {
        'eyebrow': 'Lección 06 · Práctica',
        'title': 'Automatización de Excel',
        'subtitle': (
            'Procesa, limpia y analiza hojas de cálculo automáticamente con '
            'Python y pandas en segundos.'
        ),
        'duration_min': 55,
        'level': 'Práctica con archivos reales de tu trabajo',
        'objectives': [
            'Instalar pandas y openpyxl con un solo comando.',
            'Leer un archivo .xlsx y ver su contenido en segundos sin abrir Excel.',
            'Limpiar duplicados, filas vacías y formatos inconsistentes con 3 líneas.',
            'Filtrar, agrupar y guardar nuevos archivos completamente automatizados.',
        ],
        'sections': [
            {
                'h': '1. Instalar las herramientas',
                'body': (
                    'pandas es la librería para trabajar con datos en tabla. '
                    'openpyxl le da soporte a archivos .xlsx. Las instalas juntas en '
                    'un solo comando.'
                ),
                'numbered': [
                    ('Abre la terminal', 'Dentro de VS Code o en tu sistema operativo.'),
                    ('Instala con pip', 'Ejecuta: pip install pandas openpyxl. Pip las descarga e instala.'),
                    ('Verifica', 'Crea un script con: import pandas; print(pandas.__version__). Si imprime una versión, quedó listo.'),
                ],
                'callout': {
                    'label': 'SI ALGO FALLA',
                    'text': (
                        'Si pip no es reconocido en tu terminal, regresa a la '
                        'Lección 2 y confirma que marcaste "Add Python to PATH". '
                        'Casi todos los problemas de instalación se reducen a eso.'
                    ),
                },
            },
            {
                'h': '2. Leer un Excel con Python',
                'body': (
                    'Una vez instalado pandas, abrir un Excel es una sola línea. '
                    'Lo importante es entender qué te entrega:'
                ),
                'numbered': [
                    ('Importa pandas', 'import pandas as pd. El "as pd" es solo para no escribir pandas todo el rato.'),
                    ('Lee el archivo', 'df = pd.read_excel("ventas.xlsx"). df es la variable que guarda toda la hoja.'),
                    ('Inspecciona con head', 'print(df.head()) te muestra las primeras 5 filas. Suficiente para verificar.'),
                ],
                'callout': {
                    'label': 'TIP DE LECTURA',
                    'text': (
                        'Un DataFrame de pandas es como una hoja de Excel cargada en '
                        'memoria. Cada columna se accede con df["nombre_columna"] y '
                        'cada fila con df.iloc[0], df.iloc[1], etc.'
                    ),
                },
            },
            {
                'h': '3. Limpieza de datos sucios',
                'body': (
                    'El 80% del trabajo con datos es limpieza. pandas resuelve los '
                    'casos más comunes con una línea cada uno:'
                ),
                'numbered': [
                    ('Quitar filas vacías', 'df = df.dropna(). Elimina cualquier fila con datos faltantes.'),
                    ('Quitar duplicados', 'df = df.drop_duplicates(). Una fila idéntica a otra se elimina.'),
                    ('Formatear texto', 'df["columna"] = df["columna"].str.strip().str.upper(). Quita espacios y pone en mayúsculas.'),
                    ('Guardar el resultado', 'df.to_excel("ventas_limpio.xlsx", index=False). El index=False evita una columna de índice extra.'),
                ],
            },
            {
                'h': '4. Filtrar y agrupar',
                'body': (
                    'Una vez limpio, las preguntas reales son: ¿quién vendió más?, '
                    '¿cuál es el promedio por región?, ¿cuántas órdenes hay por '
                    'cliente? Todo eso son una línea con pandas:'
                ),
                'bullets': [
                    'Filtro: vip = df[df["monto"] > 10000]. Solo los registros que cumplen la condición.',
                    'Agrupar y sumar: df.groupby("region")["monto"].sum(). Total por región.',
                    'Agrupar y promediar: df.groupby("vendedor")["monto"].mean(). Cambia .sum() por .mean().',
                    'Contar registros: df.groupby("cliente").size(). Cuántos por categoría.',
                    'Exportar el resumen: resumen.to_excel("resumen.xlsx").',
                ],
            },
        ],
        'three_steps': [
            ('Lees el Excel con pandas', 'Una línea para cargar todo a memoria.'),
            ('La IA escribe la limpieza', 'Le describes el problema, te da el script.'),
            ('Generas el archivo nuevo', 'to_excel guarda el resultado para tu equipo.'),
        ],
        'quick_reference': [
            'pd.read_excel("archivo.xlsx") carga la hoja en un DataFrame.',
            'df.head() muestra las primeras 5 filas para inspección rápida.',
            'df.dropna() elimina vacías; df.drop_duplicates() elimina repetidas.',
            'df.groupby("col")["x"].sum() agrupa y suma; cambia .sum() por .mean(), .count().',
            'df.to_excel("salida.xlsx", index=False) guarda sin columna de índice.',
        ],
        'next_step': (
            'Toma un Excel real de tu trabajo, uno con datos sucios. Descríbele '
            'a la IA qué problemas tiene (duplicados, columnas con formato '
            'inconsistente, filas vacías) y pide el script de limpieza completo. '
            'Compara el antes y el después.'
        ),
    },
    7: {
        'eyebrow': 'Lección 07 · Práctica',
        'title': 'Reportes Automáticos con Gráficas',
        'subtitle': (
            'Genera reportes profesionales con gráficas listas para presentar, '
            'a partir de tus datos reales y en un solo script.'
        ),
        'duration_min': 55,
        'level': 'Práctica con datos limpios (Lección 6)',
        'objectives': [
            'Instalar matplotlib en una sola línea.',
            'Elegir el tipo de gráfica correcto según tu pregunta (comparación, tendencia, proporción).',
            'Crear gráficas con título, etiquetas y colores listos para presentar.',
            'Combinar varias gráficas en un solo archivo de imagen o PDF para tu reporte mensual.',
        ],
        'sections': [
            {
                'h': '1. Instalar matplotlib',
                'body': (
                    'matplotlib es la librería estándar para crear gráficas en '
                    'Python. Se instala igual que pandas, en una sola línea.'
                ),
                'numbered': [
                    ('Instala con pip', 'pip install matplotlib. Si ya tenías pandas, esto se instala junto.'),
                    ('Importa', 'import matplotlib.pyplot as plt. plt es el alias estándar.'),
                    ('Verifica', 'Una gráfica de prueba: plt.plot([1,2,3]); plt.savefig("test.png"). Si se crea el archivo, está listo.'),
                ],
            },
            {
                'h': '2. Qué gráfica para qué pregunta',
                'body': (
                    'La pregunta correcta determina la gráfica correcta. Si eliges '
                    'mal, tu reporte confunde en vez de aclarar:'
                ),
                'bullets': [
                    'Barras: comparar cantidades entre categorías (ventas por región, asistencia por mes).',
                    'Líneas: mostrar una tendencia a lo largo del tiempo (ingresos por semana, usuarios diarios).',
                    'Pastel: mostrar la proporción de un total (cuánto representa cada producto del 100%).',
                    'Dispersión: relación entre dos variables (precio versus calidad, edad versus gasto).',
                ],
                'callout': {
                    'label': 'IDEA CLAVE',
                    'text': (
                        'Si la pregunta no se contesta en cinco segundos viendo la '
                        'gráfica, elegiste mal el tipo. Pide a la IA: "Tengo estos '
                        'datos y quiero responder X, ¿qué gráfica uso?".'
                    ),
                },
            },
            {
                'h': '3. Crear tu primera gráfica de presentación',
                'body': (
                    'Una gráfica profesional tiene siempre cinco partes. El truco es '
                    'no olvidarse de ninguna:'
                ),
                'numbered': [
                    ('Importa y prepara', 'import matplotlib.pyplot as plt y prepara los datos en listas o un DataFrame.'),
                    ('Crea la figura', 'fig, ax = plt.subplots(figsize=(10, 6)). El tamaño en pulgadas controla la calidad.'),
                    ('Dibuja con tu color de marca', 'ax.bar(categorias, valores, color="#2563eb"). Usa hex de tu paleta.'),
                    ('Pon título, ejes y leyenda', 'ax.set_title("Ventas por región"); ax.set_xlabel("Región"); ax.set_ylabel("Total MXN").'),
                    ('Guarda en alta calidad', 'plt.savefig("ventas.png", dpi=300, bbox_inches="tight"). dpi 300 es calidad presentación.'),
                ],
                'callout': {
                    'label': 'TIP DE MARCA',
                    'text': (
                        'Usa siempre los mismos colores en todos tus reportes. Define '
                        'una paleta (3 o 4 hex) y mantenla. Tu equipo va a reconocer '
                        'tus reportes al instante.'
                    ),
                },
            },
            {
                'h': '4. Reporte combinado',
                'body': (
                    'El siguiente nivel: varias gráficas en una sola imagen o PDF, '
                    'organizadas como un reporte. matplotlib lo resuelve con subplots:'
                ),
                'bullets': [
                    'fig, axes = plt.subplots(2, 2, figsize=(14, 10)) crea una grilla 2x2.',
                    'axes[0,0].bar(...), axes[0,1].plot(...), etc. Cada celda es una gráfica.',
                    'plt.tight_layout() acomoda los espacios automáticamente.',
                    'plt.savefig("reporte_mensual.pdf") guarda como PDF, listo para imprimir.',
                    'Para nombrar archivos por fecha: usa from datetime import datetime y datetime.now().strftime("%Y%m").',
                ],
            },
        ],
        'three_steps': [
            ('Tienes los datos limpios', 'Un DataFrame o lista listo para graficar.'),
            ('La IA crea la gráfica', 'Le describes la pregunta, te da el script.'),
            ('Tú la presentas', 'Imagen o PDF listo para tu junta.'),
        ],
        'quick_reference': [
            'Pregunta primero: ¿comparar (barras), tendencia (líneas) o proporción (pastel)?',
            'Siempre título, etiquetas de ejes y leyenda; sin contexto la gráfica no comunica.',
            'plt.savefig("archivo.png", dpi=300, bbox_inches="tight") = calidad presentación.',
            'Usa los mismos colores hex en todos tus reportes para construir tu marca.',
            'plt.subplots(filas, columnas) organiza varias gráficas en una sola imagen.',
        ],
        'next_step': (
            'Crea un reporte mensual de un proceso real (ventas, asistencias, '
            'productividad, lo que sea) con tres gráficas: una de barras, una de '
            'líneas y una de pastel. Guárdalo como PDF y compártelo con tu equipo.'
        ),
    },
    8: {
        'eyebrow': 'Lección 08 · Práctica',
        'title': 'Dashboards Interactivos',
        'subtitle': (
            'Construye dashboards web interactivos con Streamlit y compártelos '
            'gratis para que tu equipo los use desde el navegador.'
        ),
        'duration_min': 60,
        'level': 'Práctica con pandas y matplotlib instalados',
        'objectives': [
            'Instalar Streamlit en una sola línea y correr tu primer dashboard.',
            'Construir un dashboard con KPIs, filtros laterales, gráficas y tablas en menos de 50 líneas.',
            'Agregar widgets interactivos (selectbox, slider, date input) para que tu equipo explore los datos.',
            'Compartir tu dashboard gratis en internet con Streamlit Cloud.',
        ],
        'sections': [
            {
                'h': '1. Instalar Streamlit y Plotly',
                'body': (
                    'Streamlit convierte un script de Python en un dashboard web '
                    'interactivo. Plotly le da las gráficas que el usuario puede '
                    'hacer zoom y filtrar con el cursor.'
                ),
                'numbered': [
                    ('Instala juntos', 'pip install streamlit plotly. Pip baja ambas en un solo paso.'),
                    ('Crea un archivo', 'app.py con el contenido mínimo: import streamlit as st; st.title("Hola Dashboard").'),
                    ('Verifica con streamlit run', 'En la terminal: streamlit run app.py. Se abre tu navegador con el dashboard.'),
                ],
                'callout': {
                    'label': 'TIP',
                    'text': (
                        'No corras tu script con python app.py. Streamlit necesita '
                        'su propio comando streamlit run para servir el dashboard '
                        'como página web local.'
                    ),
                },
            },
            {
                'h': '2. Anatomía de un dashboard',
                'body': (
                    'Casi todo dashboard útil tiene los mismos cinco elementos. '
                    'Si los conoces, puedes armar el siguiente en minutos:'
                ),
                'numbered': [
                    ('Título y descripción', 'st.title("Ventas Mensuales") y st.write("Reporte interactivo de ventas").'),
                    ('KPIs principales', 'st.metric("Total ventas", "$1.2M", "+8%") muestra valor y variación.'),
                    ('Filtros laterales', 'st.sidebar.selectbox("Región", regiones) deja al usuario filtrar.'),
                    ('Gráficas interactivas', 'st.plotly_chart(fig) muestra la gráfica con zoom y tooltips.'),
                    ('Tabla de detalle', 'st.dataframe(df) deja al usuario buscar y ordenar la tabla.'),
                ],
                'callout': {
                    'label': 'IDEA CLAVE',
                    'text': (
                        'Streamlit ejecuta tu script de arriba hacia abajo cada vez '
                        'que el usuario interactúa. Eso significa que tus filtros '
                        'son solo variables normales que cambian; el dashboard se '
                        'recalcula automáticamente.'
                    ),
                },
            },
            {
                'h': '3. Cómo ejecutar y editar en vivo',
                'body': (
                    'Streamlit tiene una de las mejores experiencias de desarrollo: '
                    'guardas el archivo y el navegador se actualiza solo.'
                ),
                'numbered': [
                    ('Levanta el servidor', 'streamlit run app.py. Se abre el navegador en http://localhost:8501.'),
                    ('Edita en VS Code', 'Cambia el código, guarda con Ctrl+S. Streamlit detecta el cambio.'),
                    ('Refresca con un click', 'En el navegador aparece un botón "Rerun"; un click y vuelve a correr.'),
                ],
                'callout': {
                    'label': 'SI ALGO FALLA',
                    'text': (
                        'Si dice "Port 8501 is already in use", otro Streamlit ya '
                        'está corriendo. Cierra esa pestaña o corre con un puerto '
                        'distinto: streamlit run app.py --server.port 8502.'
                    ),
                },
            },
            {
                'h': '4. Widgets interactivos y compartir gratis',
                'body': (
                    'Los widgets son las "preguntas" que el dashboard le hace al '
                    'usuario. Combinados, te dejan armar experiencias casi como una '
                    'app real:'
                ),
                'bullets': [
                    'st.selectbox: el usuario elige una opción de una lista.',
                    'st.multiselect: el usuario elige varias opciones (varias regiones a la vez).',
                    'st.slider: rango numérico (precio de 0 a 1000).',
                    'st.date_input: el usuario elige un rango de fechas.',
                    'st.file_uploader: el usuario sube su propio Excel y el dashboard lo analiza.',
                    'Para publicar gratis: sube tu repo a GitHub, conéctalo a streamlit.io/cloud y obtienes una URL pública.',
                ],
            },
        ],
        'three_steps': [
            ('Tienes los datos', 'Un Excel limpio o un DataFrame listo.'),
            ('La IA arma el dashboard', 'Le describes los KPIs y filtros que quieres.'),
            ('Tu equipo lo usa', 'Compartes la URL de Streamlit Cloud y listo.'),
        ],
        'quick_reference': [
            'streamlit run app.py abre el dashboard en http://localhost:8501.',
            'st.title, st.write, st.metric, st.plotly_chart, st.dataframe: los 5 elementos base.',
            'st.sidebar.* mantiene filtros aparte del contenido principal.',
            'Cuando el usuario cambia un widget, todo el script se vuelve a correr.',
            'Streamlit Cloud publica tu dashboard gratis con un git push, URL pública incluida.',
        ],
        'next_step': (
            'Toma los datos que limpiaste en la Lección 6 y arma un dashboard '
            'con dos KPIs (total y promedio), un filtro lateral por categoría '
            'y una gráfica interactiva. Súbelo a Streamlit Cloud y comparte la '
            'URL con un colega real.'
        ),
    },
    # v3.45: Lessons 9-13. Same dict shape; renderer untouched.
    9: {
        'eyebrow': 'Lección 09 · Práctica',
        'title': 'Web Scraping Ético',
        'subtitle': (
            'Extrae datos de páginas web automáticamente con Python, y hazlo '
            'de forma responsable y respetuosa con cada sitio.'
        ),
        'duration_min': 55,
        'level': 'Práctica con Python y pandas instalados',
        'objectives': [
            'Instalar requests y Beautiful Soup en un solo comando.',
            'Entender los 3 pasos del scraping: descargar, parsear, extraer.',
            'Construir un scraper que respete robots.txt, use delays y maneje errores.',
            'Guardar los datos extraídos directamente en un Excel para usarlos en pandas.',
        ],
        'sections': [
            {
                'h': '1. Instalar las herramientas',
                'body': (
                    'requests descarga páginas web. Beautiful Soup (bs4) lee el HTML '
                    'descargado y te deja buscar dentro de él. lxml es el motor que '
                    'hace que bs4 sea rápido. Se instalan en una línea.'
                ),
                'numbered': [
                    ('Instala con pip', 'pip install requests beautifulsoup4 lxml. Las tres juntas.'),
                    ('Importa en tu script', 'import requests; from bs4 import BeautifulSoup.'),
                    ('Verifica con un GET', 'r = requests.get("https://example.com"); print(r.status_code). Si imprime 200, todo bien.'),
                ],
                'callout': {
                    'label': 'SI ALGO FALLA',
                    'text': (
                        'Un status_code distinto de 200 significa que el sitio te '
                        'rechazó. Casi siempre se arregla agregando un header de '
                        'User-Agent que se vea como navegador normal.'
                    ),
                },
            },
            {
                'h': '2. Los 3 pasos del web scraping',
                'body': (
                    'Cualquier scraper que escribas, sin importar el sitio, sigue el '
                    'mismo flujo. Reconocer los tres pasos te quita el miedo a HTML '
                    'que no entiendes:'
                ),
                'numbered': [
                    ('Descarga', 'r = requests.get(url, headers={"User-Agent": "..."}). Trae el HTML completo.'),
                    ('Parsea', 'soup = BeautifulSoup(r.text, "lxml"). Convierte el HTML en algo navegable.'),
                    ('Extrae', 'soup.find_all("h2", class_="titulo"). Saca lo que necesitas.'),
                ],
                'callout': {
                    'label': 'IDEA CLAVE',
                    'text': (
                        'Antes de escribir código, abre el sitio en tu navegador y '
                        'pulsa F12 para inspeccionar el elemento que quieres. Mira '
                        'qué etiqueta lo envuelve y qué clase tiene. Eso es exactamente '
                        'lo que le vas a pedir a find o find_all.'
                    ),
                },
            },
            {
                'h': '3. Tu primer scraper',
                'body': (
                    'Los dos métodos que vas a usar el 90% del tiempo son find y '
                    'find_all. La diferencia es simple: find te da el primer match, '
                    'find_all te da todos.'
                ),
                'bullets': [
                    'soup.find("h1"): la primera etiqueta h1 de la página.',
                    'soup.find_all("a", class_="link"): todas las etiquetas a con clase link.',
                    'elemento.text.strip(): saca el texto limpio sin espacios.',
                    'elemento["href"]: saca un atributo (como la URL de un enlace).',
                    'soup.select("div.card h3"): selectores CSS estilo jQuery, útil para anidación.',
                ],
            },
            {
                'h': '4. Ética y guardado en Excel',
                'body': (
                    'Un scraper profesional no es solo el que extrae datos, es el que '
                    'no daña al sitio y guarda lo que saca de forma reutilizable:'
                ),
                'numbered': [
                    ('Revisa /robots.txt', 'Ve a sitio.com/robots.txt y respeta lo que diga Disallow.'),
                    ('Identifícate', 'Agrega headers={"User-Agent": "MiBot/1.0 (correo@tu.com)"}. Los administradores te pueden contactar si causas problemas.'),
                    ('Espera entre requests', 'import time; time.sleep(1) entre llamadas. No bombardees el servidor.'),
                    ('Maneja los errores', 'try/except alrededor de tu request para no morir si una página falla.'),
                    ('Guarda en Excel', 'pandas.DataFrame(resultados).to_excel("datos.xlsx", index=False). Listo para analizar.'),
                ],
                'callout': {
                    'label': 'RECUERDA',
                    'text': (
                        'Si el sitio cobra por sus datos o tiene una API pública, '
                        'usa la API. El scraping es para datos abiertos que no '
                        'tienen otra forma de descargarse.'
                    ),
                },
            },
        ],
        'three_steps': [
            ('Eliges la URL', 'Inspeccionas el HTML con F12 para ubicar lo que quieres.'),
            ('La IA escribe el scraper', 'requests + BeautifulSoup + delays + manejo de errores.'),
            ('Tú guardas en Excel', 'pandas convierte la lista de resultados en un .xlsx limpio.'),
        ],
        'quick_reference': [
            'requests.get(url) descarga la página; revisa status_code == 200.',
            'BeautifulSoup(html, "lxml") convierte HTML en estructura navegable.',
            'find devuelve el primer match; find_all devuelve todos.',
            'Siempre incluye User-Agent identificándote y time.sleep entre requests.',
            'Respeta robots.txt; si hay una API, úsala en lugar del scraping.',
        ],
        'next_step': (
            'Elige un sitio que publique datos abiertos (precios públicos, '
            'noticias, listas de productos). Inspecciona con F12, pide a la IA '
            'el scraper con User-Agent y delays, ejecuta y guarda el resultado '
            'en un Excel listo para pandas.'
        ),
    },
    10: {
        'eyebrow': 'Lección 10 · Proyecto Final',
        'title': 'Proyecto Final Corporativo',
        'subtitle': (
            'Integra todo lo que aprendiste en un sistema completo: lee Excel, '
            'calcula métricas, genera gráficas y guarda el reporte automáticamente.'
        ),
        'duration_min': 90,
        'level': 'Proyecto cap-stone, integra Lecciones 1 a 9',
        'objectives': [
            'Conectar las 5 piezas que ya conoces en un solo flujo: pandas, matplotlib, datetime, os y clases.',
            'Construir un sistema reutilizable con una clase ReporteCorporativo que orquesta todo.',
            'Generar un reporte con 4 gráficas y un resumen ejecutivo con un solo comando.',
            'Personalizar el sistema para tu industria sin tocar la arquitectura base.',
        ],
        'sections': [
            {
                'h': '1. La arquitectura del sistema',
                'body': (
                    'Un buen sistema de reportes tiene siempre las mismas cinco '
                    'fases. Entender la arquitectura te deja adaptarlo a cualquier '
                    'dataset, no solo al de ejemplo:'
                ),
                'numbered': [
                    ('Cargar', 'pd.read_excel descarga el archivo de origen.'),
                    ('Limpiar', 'dropna, drop_duplicates y to_datetime sobre las columnas necesarias.'),
                    ('Calcular', 'groupby y agregaciones para obtener las métricas reales.'),
                    ('Graficar', 'matplotlib.subplots para 4 gráficas en una sola imagen.'),
                    ('Guardar', 'savefig para la imagen y to_excel para el resumen en datos.'),
                ],
                'callout': {
                    'label': 'IDEA CLAVE',
                    'text': (
                        'Cada fase es un método independiente. Si mañana cambia el '
                        'dataset, solo cambias la fase "cargar"; las demás siguen '
                        'funcionando porque trabajan con un DataFrame estándar.'
                    ),
                },
            },
            {
                'h': '2. Organizar el sistema como una clase',
                'body': (
                    'Las clases en Python son moldes con datos y métodos juntos. Para '
                    'un sistema que se va a usar varias veces, una clase es más '
                    'limpia que un script con variables sueltas:'
                ),
                'numbered': [
                    ('Define la clase', 'class ReporteCorporativo: junto con un __init__(self, archivo) que guarda la ruta.'),
                    ('Un método por fase', 'self.cargar(), self.limpiar(), self.calcular(), self.graficar(), self.guardar().'),
                    ('Un método orquestador', 'self.ejecutar() llama a los otros cinco en orden. Punto único de entrada.'),
                    ('Bloque main', 'if __name__ == "__main__": ReporteCorporativo("ventas.xlsx").ejecutar().'),
                ],
            },
            {
                'h': '3. Las 4 gráficas del reporte',
                'body': (
                    'matplotlib.subplots(2, 2) te da una grilla 2x2 ideal para un '
                    'reporte ejecutivo. Una mezcla típica que comunica bien:'
                ),
                'bullets': [
                    'Arriba-izquierda: barras horizontales con top 10 vendedores o productos.',
                    'Arriba-derecha: línea de tendencia mensual del KPI principal.',
                    'Abajo-izquierda: pastel con la distribución por región o categoría.',
                    'Abajo-derecha: barras agrupadas con comparación contra el periodo anterior.',
                ],
                'callout': {
                    'label': 'TIP DE PRESENTACIÓN',
                    'text': (
                        'Antes de generar, usa os.makedirs("reportes", exist_ok=True) '
                        'para crear la carpeta destino. Después guarda con un nombre '
                        'que incluya la fecha: f"reportes/reporte_{datetime.now():%Y_%m}.png".'
                    ),
                },
            },
            {
                'h': '4. Ejecutar, personalizar, escalar',
                'body': (
                    'El sistema termina en un solo comando: python reporte.py. Para '
                    'adaptarlo a tu industria, las cinco palancas son:'
                ),
                'bullets': [
                    'Cambia el archivo en __init__: cualquier .xlsx con las mismas columnas funciona.',
                    'Ajusta las columnas que limpia y agrupa según tu negocio.',
                    'Reemplaza los títulos y colores de las gráficas con tu marca.',
                    'Agrega un sexto método para enviar el reporte por correo automáticamente.',
                    'Programa la ejecución mensual con cron en Mac/Linux o el Programador de tareas en Windows.',
                ],
            },
        ],
        'three_steps': [
            ('Diseñas el sistema', 'Cinco fases: cargar, limpiar, calcular, graficar, guardar.'),
            ('La IA escribe la clase', 'ReporteCorporativo con un método por fase y un orquestador.'),
            ('Tú lo ejecutas mensualmente', 'python reporte.py y obtienes la imagen lista para presentar.'),
        ],
        'quick_reference': [
            'Cinco fases: cargar, limpiar, calcular, graficar, guardar.',
            'Una clase con un método por fase + ejecutar() como orquestador.',
            'os.makedirs(carpeta, exist_ok=True) crea la carpeta sin fallar si ya existe.',
            'datetime.now().strftime("%Y_%m") da fecha estable para nombres de archivos.',
            'Programa la ejecución con cron o el Programador de tareas y olvídate.',
        ],
        'next_step': (
            'Toma un proceso recurrente real de tu trabajo (reporte mensual de '
            'ventas, asistencias, KPIs operativos). Diseña el flujo en cinco '
            'fases, pide a la IA la clase completa y ejecútalo el primer día '
            'del próximo mes. Si funciona bien, programa la ejecución automática.'
        ),
    },
    11: {
        'eyebrow': 'Lección 11 · Seguridad',
        'title': 'Seguridad y Buenas Prácticas con IA',
        'subtitle': (
            'Protege la información tuya y de tu empresa cuando trabajas con '
            'asistentes de IA. Lo que nunca compartas, y cómo trabajar igual.'
        ),
        'duration_min': 25,
        'level': 'Para todo profesional que use IA en su trabajo',
        'objectives': [
            'Clasificar tus datos en tres niveles: prohibidos, sensibles y seguros.',
            'Usar la técnica del archivo ficticio para resolver problemas reales sin exponer datos reales.',
            'Guardar tus API keys en variables de entorno, no en el código.',
            'Revisar el output de la IA antes de copiarlo a producción.',
        ],
        'sections': [
            {
                'h': '1. Clasifica tus datos antes de compartir',
                'body': (
                    'No todos los datos son iguales. La regla mental: antes de '
                    'pegar algo en un chat con IA, pregúntate en qué categoría '
                    'cae. Si dudas, trátalo como prohibido:'
                ),
                'bullets': [
                    'Prohibidos: contraseñas, API keys, datos de tarjetas, credenciales bancarias, números de seguro social.',
                    'Sensibles: nombres reales de clientes, correos privados, salarios, contratos, código propietario completo.',
                    'Seguros: snippets aislados, datos de ejemplo, errores con valores reemplazados, código abierto.',
                ],
                'callout': {
                    'label': 'MUY IMPORTANTE',
                    'text': (
                        'Cualquier chat público con IA puede ser usado para entrenar '
                        'el modelo. Trata cada prompt como si lo fueras a publicar '
                        'en Twitter. Si no lo publicarías ahí, no lo pegues aquí.'
                    ),
                },
            },
            {
                'h': '2. La técnica del archivo ficticio',
                'body': (
                    'Cuando necesites ayuda con un dataset real pero los datos son '
                    'sensibles, no compartas el original. Genera un equivalente '
                    'ficticio que tenga la misma estructura:'
                ),
                'numbered': [
                    ('Identifica el esquema', 'Cuáles son las columnas, qué tipos tienen, cuántas filas.'),
                    ('Pide a la IA un dataset de ejemplo', 'Con los mismos nombres de columna y tipos, pero datos inventados.'),
                    ('Trabaja el problema con el ficticio', 'La IA te entrega el script que necesitas.'),
                    ('Aplica el script al archivo real localmente', 'Sin volver a compartir nada con la IA.'),
                ],
            },
            {
                'h': '3. Genera datos ficticios con Python',
                'body': (
                    'Para datasets más grandes, deja que Python te los genere. La '
                    'librería Faker crea nombres, correos, direcciones y empresas '
                    'falsas pero realistas:'
                ),
                'numbered': [
                    ('Instala', 'pip install faker pandas.'),
                    ('Importa', 'from faker import Faker; fake = Faker("es_MX") para datos en español de México.'),
                    ('Genera filas', 'data = [{"nombre": fake.name(), "correo": fake.email()} for _ in range(100)].'),
                    ('Guarda como Excel', 'pd.DataFrame(data).to_excel("clientes_ficticios.xlsx", index=False). Listo para compartir.'),
                ],
                'callout': {
                    'label': 'TIP',
                    'text': (
                        'Si tu dataset tiene fechas, montos o categorías específicas, '
                        'usa fake.date_between, fake.pyfloat y random.choice para que '
                        'el archivo ficticio respete los mismos rangos y patrones.'
                    ),
                },
            },
            {
                'h': '4. Buenas prácticas de seguridad',
                'body': (
                    'Más allá de los datos: cómo manejas el código, las llaves y la '
                    'verificación del output también cuenta:'
                ),
                'bullets': [
                    'Las API keys nunca van en el código. Usa variables de entorno (.env + python-dotenv).',
                    'No subas un .env al repositorio. Agrégalo a .gitignore al inicio del proyecto.',
                    'Si la IA te da código que conecta a una base de datos, revisa la cadena de conexión antes de ejecutar.',
                    'Si la IA te da código que borra archivos o tablas, lee dos veces antes de correr. Mejor probar en una copia.',
                    'Cuando termines, borra o resume los chats. No dejes prompts con detalles operativos abiertos por meses.',
                ],
                'callout': {
                    'label': 'RECUERDA',
                    'text': (
                        'La IA es una herramienta poderosa pero no juzga lo que le '
                        'pides. Tú eres responsable de lo que compartes y de lo que '
                        'ejecutas. Esa responsabilidad no se delega.'
                    ),
                },
            },
        ],
        'three_steps': [
            ('Clasificas el dato', 'Prohibido, sensible o seguro. Si dudas, trátalo como prohibido.'),
            ('Trabajas con ficticio', 'Generas un equivalente con la misma forma, datos inventados.'),
            ('Aplicas el resultado local', 'El script lo corres en tu máquina, sobre los datos reales.'),
        ],
        'quick_reference': [
            'Prohibido: contraseñas, API keys, datos bancarios, identificadores oficiales.',
            'Sensible: nombres reales de clientes, salarios, código propietario completo.',
            'API keys: variables de entorno + .env en .gitignore. Nunca en el código.',
            'Para datasets sensibles: genera un equivalente ficticio con Faker.',
            'Revisa siempre el código que borra o modifica antes de ejecutarlo.',
        ],
        'next_step': (
            'Revisa los últimos cinco prompts que le pasaste a la IA. ¿Compartiste '
            'datos prohibidos o sensibles sin querer? Crea un archivo ficticio '
            'equivalente para el dataset más sensible que tengas y trabaja siempre '
            'desde ahí de aquí en adelante.'
        ),
    },
    12: {
        'eyebrow': 'Lección 12 · Herramientas Reales',
        'title': 'Crea tu Recetario Familiar en HTML',
        'subtitle': (
            'Diseña una página web hermosa con las recetas de tu familia, lista '
            'para imprimir, regalar o subir como tu primer sitio.'
        ),
        'duration_min': 40,
        'level': 'Práctica abierta, sin requisitos previos',
        'objectives': [
            'Entender qué es HTML y por qué un archivo .html abre directo en cualquier navegador.',
            'Escribir un prompt que le pida a la IA el recetario completo con CSS integrado.',
            'Guardar, abrir y compartir tu recetario sin instalar nada extra.',
            'Pedir variaciones (modo oscuro, estilo de impresión, fotos placeholder) sin tocar código.',
        ],
        'sections': [
            {
                'h': '1. Qué es HTML y por qué te conviene',
                'body': (
                    'HTML es el lenguaje con el que se escribe la web. Un archivo '
                    '.html es solo texto plano que el navegador interpreta y '
                    'convierte en una página. Lo bueno: no necesitas servidor, no '
                    'necesitas instalación, solo doble click y se abre.'
                ),
                'bullets': [
                    'Un solo archivo .html basta. Lo abres con doble click.',
                    'El CSS (los estilos) puede ir dentro del mismo archivo dentro de una etiqueta style.',
                    'No necesitas dominio, hosting ni nada extra para usarlo en tu computadora.',
                    'Lo puedes regalar como archivo o subir gratis a GitHub Pages después.',
                ],
            },
            {
                'h': '2. El prompt perfecto para tu recetario',
                'body': (
                    'La IA construye lo que tú le describas. Para un recetario, el '
                    'prompt completo le dice quién eres, qué quieres, cómo lo '
                    'quieres y qué evitar:'
                ),
                'callout': {
                    'label': 'PLANTILLA DEL PROMPT',
                    'text': (
                        'Soy un usuario sin experiencia técnica. Quiero un archivo '
                        'HTML completo con CSS integrado que contenga un recetario '
                        'familiar con tres recetas: [nombre 1], [nombre 2], [nombre 3]. '
                        'Cada receta debe tener título, ingredientes en lista, pasos '
                        'numerados, tiempo de preparación, y un placeholder para foto. '
                        'Estilo elegante, tipografía serif para los títulos, colores '
                        'cálidos. Optimízalo para imprimir. Dame todo en un solo archivo.'
                    ),
                },
            },
            {
                'h': '3. Guardar y abrir tu recetario',
                'body': (
                    'Una vez que la IA te entregue el HTML completo, el flujo de '
                    'uso es de tres pasos:'
                ),
                'numbered': [
                    ('Crea un archivo .html', 'En VS Code o Bloc de notas: nuevo archivo, guardar como "recetario.html". Asegúrate de incluir la extensión.'),
                    ('Pega y guarda', 'Pega el código completo que te dio la IA, guarda con Ctrl+S.'),
                    ('Abre con doble click', 'Doble click en el archivo y se abre en tu navegador. Si no, click derecho, "Abrir con", elige Chrome o Edge.'),
                ],
                'callout': {
                    'label': 'TIP',
                    'text': (
                        'Para imprimirlo bonito, en el navegador haz Ctrl+P, elige '
                        '"Guardar como PDF" como destino. Te queda un PDF compartible '
                        'que respeta el diseño exactamente.'
                    ),
                },
            },
            {
                'h': '4. Personalizar con prompts adicionales',
                'body': (
                    'No tienes que tocar el código a mano. Pide variaciones a la IA y '
                    'reemplaza el archivo cuando una te guste más:'
                ),
                'bullets': [
                    'Agrégale una sección de "trucos de la abuela" al inicio.',
                    'Cambia los colores a tonos pastel con detalles dorados.',
                    'Agrega un índice clickable al inicio para saltar a cada receta.',
                    'Hazlo responsive para que se vea bien en celular.',
                    'Agrégale botones para compartir por WhatsApp y por correo.',
                ],
            },
        ],
        'three_steps': [
            ('Describes el recetario', 'Cuántas recetas, qué estilo, qué incluir.'),
            ('La IA construye el HTML', 'Un archivo completo con estilos integrados.'),
            ('Tú lo abres y lo regalas', 'Doble click, listo. Imprime, comparte, regala.'),
        ],
        'quick_reference': [
            'HTML es texto plano que el navegador interpreta como página.',
            'Un solo archivo .html basta: CSS dentro de una etiqueta style.',
            'Doble click en el archivo y se abre en tu navegador.',
            'Ctrl+P en el navegador te genera un PDF compartible.',
            'Para cambiar el diseño, pide variaciones a la IA y reemplaza el archivo.',
        ],
        'next_step': (
            'Elige tres recetas familiares que quieras conservar. Llena la '
            'plantilla del prompt con los nombres y pide a la IA tu recetario. '
            'Guárdalo, ábrelo, exporta a PDF y mándaselo a un familiar como '
            'regalo. Es tu primer proyecto web entregado.'
        ),
    },
    13: {
        'eyebrow': 'Lección 13 · Herramientas Reales',
        'title': 'Diseña Invitaciones y Tarjetas Digitales',
        'subtitle': (
            'Crea invitaciones profesionales en HTML para cualquier evento, con '
            'animaciones y RSVP, listas para compartir por WhatsApp.'
        ),
        'duration_min': 35,
        'level': 'Práctica abierta, ideal después del recetario',
        'objectives': [
            'Elegir el tipo de invitación correcto para tu evento (cumpleaños, boda, graduación, baby shower).',
            'Pedirle a la IA una invitación con animaciones CSS y diseño mobile-first.',
            'Agregar una sección RSVP básica para confirmar asistencia.',
            'Compartir tu invitación por WhatsApp, correo o como link directo.',
        ],
        'sections': [
            {
                'h': '1. Qué tipos de invitaciones puedes crear',
                'body': (
                    'Cualquier evento que tenga fecha, lugar y motivo se puede '
                    'invitar con un HTML. La diferencia está en el tono y el '
                    'estilo visual que pidas:'
                ),
                'bullets': [
                    'Cumpleaños: colores vibrantes, animaciones de confeti, countdown.',
                    'Boda: serif elegante, paleta neutra, RSVP con menú a elegir.',
                    'Quinceañera: tonos pastel o dorados, animación de "abrir" la invitación.',
                    'Graduación: colores institucionales, logo de la escuela, foto del graduado.',
                    'Baby shower: ilustraciones de bebé, predicciones de género o nombre, juegos opcionales.',
                ],
            },
            {
                'h': '2. El prompt para tu invitación',
                'body': (
                    'Un buen prompt para invitaciones tiene fecha, lugar, motivo, '
                    'tono y nivel de animación. Cuanto más detalle des, menos '
                    'iteraciones necesitas:'
                ),
                'callout': {
                    'label': 'PLANTILLA DEL PROMPT',
                    'text': (
                        'Soy un usuario sin experiencia técnica. Quiero un archivo '
                        'HTML completo con CSS integrado para una invitación de '
                        '[motivo]. Detalles: [fecha], [hora], [lugar con dirección]. '
                        'Tono [elegante / festivo / minimalista]. Animaciones CSS '
                        'suaves al cargar. Sección RSVP con dos botones (asistiré / '
                        'no podré). Diseño mobile-first para que se vea bien en '
                        'WhatsApp. Dame todo en un solo archivo.'
                    ),
                },
            },
            {
                'h': '3. Animaciones y RSVP',
                'body': (
                    'Las animaciones suaves le dan vida a la invitación sin '
                    'distraer. La IA puede generar tres tipos con muy poco código:'
                ),
                'bullets': [
                    'Fade-in al cargar: el contenido aparece con suavidad cuando alguien abre el archivo.',
                    'Countdown timer: muestra cuántos días faltan; pídele que se actualice con JavaScript simple.',
                    'Botones RSVP: cambian de color cuando se hace tap y guardan la respuesta con un mailto: o un link a WhatsApp.',
                ],
                'callout': {
                    'label': 'IDEA CLAVE',
                    'text': (
                        'No le pidas a la IA "una base de datos para guardar RSVP". '
                        'Esa complejidad no vale la pena para una invitación. Usa '
                        'mailto: o un link a tu WhatsApp; los invitados confirman '
                        'por ahí.'
                    ),
                },
            },
            {
                'h': '4. Compartir por WhatsApp y otras vías',
                'body': (
                    'Una invitación HTML se puede compartir de varias formas. La '
                    'que más conviene depende de cuántos invitados tengas:'
                ),
                'numbered': [
                    ('Como PDF', 'Abre el archivo en el navegador, Ctrl+P, guarda como PDF y mándalo por WhatsApp. Funciona en cualquier teléfono.'),
                    ('Como imagen', 'Captura de pantalla del navegador. Útil para historias de Instagram o WhatsApp Status.'),
                    ('Como link público', 'Sube el .html a GitHub Pages gratis. Compartes una URL única que cada invitado abre directo en su navegador.'),
                    ('Con un dominio propio', 'Si quieres mejor branding, conecta GitHub Pages a un dominio (ej: nuestraboda.com.mx).'),
                ],
            },
        ],
        'three_steps': [
            ('Describes el evento', 'Motivo, fecha, lugar, tono que quieres.'),
            ('La IA arma la invitación', 'HTML completo con animaciones y RSVP.'),
            ('Tú la compartes', 'PDF para WhatsApp o link público para todos.'),
        ],
        'quick_reference': [
            'Un solo archivo .html con CSS integrado es suficiente.',
            'Mobile-first: el 90% de los invitados la abre desde el celular.',
            'RSVP simple = mailto: o link a WhatsApp; no necesitas base de datos.',
            'PDF para enviar por WhatsApp; GitHub Pages para link público gratis.',
            'Pide variaciones (más festivo, más sobrio, con countdown) cuando quieras ajustes.',
        ],
        'next_step': (
            'Piensa en un evento real que vaya a pasar pronto (cumpleaños, '
            'fiesta, reunión). Llena la plantilla del prompt y pide la '
            'invitación a la IA. Ábrela, exporta a PDF y mándalo por WhatsApp '
            'a tres personas. Si la respuesta es buena, pasa al link público.'
        ),
    },
    # v3.46: Lessons 14-18. Same dict shape; renderer + view untouched.
    14: {
        'eyebrow': 'Lección 14 · Herramientas Reales',
        'title': 'Construye tu Portafolio o Página Profesional',
        'subtitle': (
            'Crea tu presencia profesional en la web con un solo archivo HTML, '
            'sin pagar diseñador y sin saber programar.'
        ),
        'duration_min': 45,
        'level': 'Práctica abierta, ideal después del recetario y la invitación',
        'objectives': [
            'Entender las 5 secciones que toda página profesional necesita.',
            'Escribir un prompt que le pida a la IA tu portafolio completo en un solo archivo.',
            'Personalizar la paleta y la tipografía para que se vea como tu marca.',
            'Publicar gratis en GitHub Pages o Netlify con una URL pública para tu LinkedIn.',
        ],
        'sections': [
            {
                'h': '1. Las 5 secciones que toda página profesional necesita',
                'body': (
                    'Una página personal o portafolio que convierte siempre tiene '
                    'los mismos cinco bloques, en este orden. Reconocerlos te '
                    'permite describirle a la IA exactamente qué quieres:'
                ),
                'bullets': [
                    'Hero: tu nombre, tu rol en una línea, una foto y un CTA principal.',
                    'Sobre mí: dos párrafos sobre tu historia, tu enfoque y a quién ayudas.',
                    'Servicios o proyectos: 3 a 6 tarjetas con título, descripción corta y resultado clave.',
                    'Testimonios: 2 a 4 comentarios reales de clientes, con foto placeholder si no tienes una.',
                    'Contacto: botones a WhatsApp, correo y LinkedIn. Sin formularios complicados.',
                ],
            },
            {
                'h': '2. El prompt para tu portafolio',
                'body': (
                    'Como con cualquier proyecto de HTML, el prompt completo te '
                    'ahorra iteraciones. Llena cada corchete con tu información real '
                    'antes de enviarlo:'
                ),
                'callout': {
                    'label': 'PLANTILLA DEL PROMPT',
                    'text': (
                        'Soy [tu rol] que ayuda a [tu cliente ideal] a [resultado]. '
                        'Quiero un archivo HTML completo con CSS integrado para mi '
                        'portafolio. Incluye: hero con mi nombre [nombre] y la frase '
                        '[propuesta de valor], sección Sobre mí con [logros clave], '
                        '3 servicios ([s1], [s2], [s3]), 2 testimonios y botones de '
                        'contacto (WhatsApp [tel], correo [mail], LinkedIn [url]). '
                        'Estilo profesional, paleta [tus colores], tipografía sans '
                        'moderna. Diseño responsive mobile-first. Dame todo en un '
                        'solo archivo .html.'
                    ),
                },
            },
            {
                'h': '3. Iterar con prompts adicionales',
                'body': (
                    'Cuando la primera versión esté en pantalla, no toques el código. '
                    'Pídele ajustes con prompts secundarios y la IA te entrega un '
                    'archivo nuevo cada vez:'
                ),
                'numbered': [
                    ('Cambia la paleta', 'Pasa los nuevos hex y pídele que mantenga todo lo demás igual.'),
                    ('Reorganiza secciones', 'Por ejemplo, mueve los testimonios antes de los servicios.'),
                    ('Agrega un blog o una galería', 'Cuando ya tengas más contenido para llenarlo.'),
                    ('Optimiza para impresión', 'Si lo quieres también en PDF para llevar a juntas.'),
                ],
                'callout': {
                    'label': 'TIP DE MARCA',
                    'text': (
                        'Pídele a la IA que use Google Fonts (Inter para texto, '
                        'Playfair Display para títulos da un look elegante). El '
                        'enlace de import va en el head, la IA sabe cómo agregarlo.'
                    ),
                },
            },
            {
                'h': '4. Publicar gratis con URL pública',
                'body': (
                    'Tener el archivo en tu computadora está bien. Tener una URL '
                    'pública para poner en tu LinkedIn es lo que cierra el círculo. '
                    'Dos opciones gratis:'
                ),
                'numbered': [
                    ('GitHub Pages', 'Crea un repo público, sube el index.html, activa Pages en Settings. URL: usuario.github.io/repo.'),
                    ('Netlify Drop', 'Arrastra el archivo a app.netlify.com/drop. Sin cuenta, sin git, en 30 segundos. URL aleatoria gratis.'),
                    ('Dominio propio', 'Si quieres mejor branding, compra un dominio (Namecheap, Google Domains) y conéctalo a GitHub Pages o Netlify desde su panel.'),
                ],
            },
        ],
        'three_steps': [
            ('Describes tu propuesta', 'Quién eres, a quién ayudas, con qué resultado.'),
            ('La IA construye la página', 'Un solo archivo HTML, listo para abrir.'),
            ('Tú la publicas', 'GitHub Pages o Netlify Drop, URL gratis.'),
        ],
        'quick_reference': [
            'Las 5 secciones: hero, sobre mí, servicios, testimonios, contacto.',
            'Llena la plantilla del prompt antes de enviar; ahorras iteraciones.',
            'Botones de contacto: WhatsApp, correo, LinkedIn. Sin formularios.',
            'Netlify Drop publica en 30 segundos sin cuenta; GitHub Pages necesita un repo.',
            'Si quieres marca propia, conecta un dominio desde Namecheap o Google Domains.',
        ],
        'next_step': (
            'Llena la plantilla del prompt con tu información real. Pide tu '
            'portafolio a la IA, ábrelo en el navegador, ajusta paleta y '
            'tipografía. Cuando te guste, súbelo a Netlify Drop y pega la URL '
            'en tu LinkedIn antes de que termine el día.'
        ),
    },
    15: {
        'eyebrow': 'Lección 15 · Herramientas Reales',
        'title': 'Catálogo de Productos para tu Negocio con WhatsApp',
        'subtitle': (
            'Crea un catálogo en línea con botón directo a WhatsApp por producto, '
            'listo para vendedores, artesanos y emprendedores.'
        ),
        'duration_min': 50,
        'level': 'Práctica para emprendedores y vendedores',
        'objectives': [
            'Diseñar tarjetas de producto que vendan: foto, precio, descripción corta y CTA.',
            'Crear botones de WhatsApp que abren el chat con el mensaje pre-llenado por producto.',
            'Organizar productos por categorías sin complicar el HTML.',
            'Publicar el catálogo gratis con Netlify Drop y compartir el link por WhatsApp.',
        ],
        'sections': [
            {
                'h': '1. La anatomía de un catálogo que convierte',
                'body': (
                    'Un catálogo que vende no es el más bonito, es el que reduce la '
                    'fricción entre "veo el producto" y "ya estoy chateando contigo". '
                    'Cada tarjeta de producto tiene siempre cinco elementos:'
                ),
                'bullets': [
                    'Foto del producto (placeholder si todavía no tienes; la IA usa una imagen genérica).',
                    'Nombre claro, en una sola línea.',
                    'Precio visible, en grande y en MXN.',
                    'Descripción de máximo 2 líneas. Si necesitas más, divide el producto.',
                    'Botón "Pedir por WhatsApp" en color de marca, llamativo.',
                ],
            },
            {
                'h': '2. El prompt para tu catálogo',
                'body': (
                    'Como en el recetario y el portafolio, un prompt completo te '
                    'da el catálogo de un tiro. Incluye tus productos en una lista '
                    'estructurada para que la IA no se invente nombres:'
                ),
                'callout': {
                    'label': 'PLANTILLA DEL PROMPT',
                    'text': (
                        'Soy [tipo de negocio: panadería / joyería / artesanías / '
                        'reventa]. Quiero un archivo HTML completo con CSS integrado '
                        'que muestre un catálogo de mis productos. Productos: '
                        '[lista cada producto como: nombre, precio, descripción corta, '
                        'categoría]. Cada tarjeta debe tener un botón "Pedir por '
                        'WhatsApp" que abra un chat con mi número [tu numero] y el '
                        'mensaje "Hola, me interesa [nombre del producto]". '
                        'Paleta [tus colores]. Diseño mobile-first. Dame todo en un '
                        'solo archivo.'
                    ),
                },
            },
            {
                'h': '3. Los botones de WhatsApp pre-llenados',
                'body': (
                    'El botón que cierra la venta no es "Comprar", es "Pedir por '
                    'WhatsApp" con el mensaje listo. La IA genera links wa.me con '
                    'el formato exacto:'
                ),
                'numbered': [
                    ('Estructura básica', 'https://wa.me/52[10 digitos] sin espacios. Para México agrega el 52 antes del número.'),
                    ('Mensaje pre-llenado', 'Agrega ?text= seguido del mensaje. La IA codifica los espacios automáticamente.'),
                    ('Por producto', 'Cada tarjeta tiene su propio link con el nombre del producto en el mensaje.'),
                    ('Verifica antes de publicar', 'Haz click en cada botón y confirma que el chat se abre con el mensaje correcto.'),
                ],
                'callout': {
                    'label': 'TIP DE VENTA',
                    'text': (
                        'El mensaje pre-llenado vale oro. Si dice "Hola, me interesa '
                        'el collar de plata #25", sabes exactamente qué pidió el '
                        'cliente y puedes responder rápido y específico. La fricción '
                        'baja, la conversión sube.'
                    ),
                },
            },
            {
                'h': '4. Organizar y publicar',
                'body': (
                    'Cuando ya pasaste de 6 productos, organiza por categorías. La '
                    'IA puede agregar un menú simple en la parte de arriba con '
                    'scroll-to-section:'
                ),
                'numbered': [
                    ('Define categorías', 'Por tipo (anillos, collares, aretes) o por uso (boda, diario, regalo).'),
                    ('Marca cada producto', 'Agrega la categoría como atributo data-categoria en el HTML.'),
                    ('Filtro simple', 'La IA puede agregar 4 botones que filtran por categoría con JavaScript de 5 líneas.'),
                    ('Publica gratis con Netlify Drop', 'Arrastra el archivo a app.netlify.com/drop, obtienes URL pública en segundos.'),
                    ('Comparte el link por WhatsApp', 'Pega la URL en tu estado de WhatsApp o en grupos donde vendas.'),
                ],
            },
        ],
        'three_steps': [
            ('Describes tus productos', 'Lista con nombre, precio, descripción y categoría.'),
            ('La IA arma el catálogo', 'HTML con tarjetas y botones wa.me pre-llenados.'),
            ('Tú compartes el link', 'Netlify Drop te da una URL gratis para mandar por WhatsApp.'),
        ],
        'quick_reference': [
            'Cada tarjeta: foto, nombre, precio, descripción corta, botón WhatsApp.',
            'Links wa.me/52[numero]?text=mensaje abren el chat pre-llenado.',
            'Cada botón debe mencionar el producto específico en el mensaje.',
            'Más de 6 productos: organiza por categorías con un menú scroll-to.',
            'Netlify Drop publica en 30 segundos sin cuenta; perfecto para empezar a vender.',
        ],
        'next_step': (
            'Haz una lista con tus 6 productos más vendidos: nombre, precio, '
            'descripción corta. Llena la plantilla del prompt con tu número de '
            'WhatsApp y dispárasela a la IA. Súbelo a Netlify Drop y pega el '
            'link en tu estado de WhatsApp esta misma tarde.'
        ),
    },
    16: {
        'eyebrow': 'Lección 16 · Herramientas Reales',
        'title': 'Lista del Súper Inteligente',
        'subtitle': (
            'Describe a la IA qué quieres cocinar y obtén una lista del súper '
            'organizada por pasillo. Sin código, solo prompts.'
        ),
        'duration_min': 30,
        'level': 'Práctica abierta, no requiere código',
        'objectives': [
            'Describirle a la IA un menú semanal en lenguaje natural.',
            'Pedirle que organice los ingredientes por pasillo del supermercado.',
            'Construir una plantilla de prompt reutilizable para cada semana.',
            'Exportar la lista a WhatsApp para llevarla al súper desde el celular.',
        ],
        'sections': [
            {
                'h': '1. Cómo describir tu menú a la IA',
                'body': (
                    'La IA no necesita instrucciones técnicas para esta tarea: '
                    'necesita contexto. Describe quién cocina, para cuántas personas, '
                    'qué quieres comer y qué tienes que evitar. Cuanto más natural '
                    'sea tu descripción, mejor responde:'
                ),
                'bullets': [
                    'Cuántas personas vas a alimentar y por cuántos días.',
                    'Qué platillos quieres cocinar (por nombre o por idea: "algo de pollo a la naranja").',
                    'Qué tienes que evitar (alergias, intolerancias, ingredientes que no consigues).',
                    'Qué supermercado usas (algunos pasillos varían de Walmart a Soriana a Costco).',
                ],
            },
            {
                'h': '2. Organizar por pasillo del súper',
                'body': (
                    'La diferencia entre una lista útil y una lista frustrante es el '
                    'orden. Una buena lista del súper agrupa los ingredientes por '
                    'pasillo. Le pides a la IA que use estas categorías estándar:'
                ),
                'bullets': [
                    'Frutas y verduras (perecederos frescos).',
                    'Carnes, pescados y embutidos.',
                    'Lácteos y huevos.',
                    'Abarrotes (latería, arroz, pastas, salsas).',
                    'Panadería y tortillería.',
                    'Limpieza y hogar (si te quedan productos al final).',
                ],
                'callout': {
                    'label': 'IDEA CLAVE',
                    'text': (
                        'Recorrer el súper en el orden de la lista te ahorra '
                        'regresar al pasillo donde olvidaste algo. La IA puede '
                        'incluso ordenarte las categorías en el orden físico de '
                        'tu súper si se lo dices al inicio.'
                    ),
                },
            },
            {
                'h': '3. La plantilla de prompt reutilizable',
                'body': (
                    'En vez de redescribir todo cada domingo, guarda este prompt y '
                    'solo cambia lo que vas a cocinar esa semana:'
                ),
                'callout': {
                    'label': 'PLANTILLA DEL PROMPT',
                    'text': (
                        'Vamos a cocinar para [N personas] durante [N días]. '
                        'Platillos que quiero hacer: [lista de platillos]. '
                        'Evita: [alergias / cosas que no consigo]. Compro en '
                        '[supermercado]. Dame la lista del súper organizada por '
                        'pasillo en este orden: frutas y verduras, carnes, lácteos, '
                        'abarrotes, panadería. Incluye cantidades exactas y una '
                        'columna con qué platillo usa cada ingrediente. Dame el '
                        'total estimado en MXN al final.'
                    ),
                },
            },
            {
                'h': '4. Exportar a WhatsApp y llevarla al súper',
                'body': (
                    'Lo que te pide la IA en pantalla no es lo que vas a usar en el '
                    'pasillo del súper. Necesitas que esté en tu celular, accesible '
                    'sin abrir una app aparte:'
                ),
                'numbered': [
                    ('Copia la lista completa', 'Selecciona todo el texto que te dio la IA, copia con Ctrl+C.'),
                    ('Abre WhatsApp Web o tu chat', 'Mándate la lista a ti mismo en el chat "yo" para tener acceso inmediato.'),
                    ('En el súper: marca tachando', 'WhatsApp no permite marcar como hecho, pero puedes responder con el ingrediente solo y eso lo deja arriba.'),
                    ('Pide ajuste si algo falta en el súper', 'Si no encuentras un ingrediente, pídele a la IA un sustituto rápido desde tu celular.'),
                ],
                'callout': {
                    'label': 'TIP DE VELOCIDAD',
                    'text': (
                        'Si haces esto cada semana, agrega al final del prompt: '
                        '"Lo que no use en este menú pero suelo tener en casa: '
                        '[lista]". La IA evita repetirte cosas que ya tienes.'
                    ),
                },
            },
        ],
        'three_steps': [
            ('Describes tu menú', 'Platillos, personas, días, alergias.'),
            ('La IA arma la lista', 'Organizada por pasillo, con cantidades y total.'),
            ('Tú vas al súper', 'Lista en WhatsApp, lista para recorrerse en orden.'),
        ],
        'quick_reference': [
            'Da contexto: personas, días, platillos, alergias, supermercado.',
            'Pide orden: frutas y verduras, carnes, lácteos, abarrotes, panadería.',
            'Pide cantidades exactas y total estimado en MXN al final.',
            'Guarda la plantilla y solo cambia los platillos cada semana.',
            'Mándate la lista a ti mismo por WhatsApp para tenerla en el bolsillo.',
        ],
        'next_step': (
            'Decide ahora qué vas a cocinar la próxima semana. Llena la '
            'plantilla con tus platillos, pásasela a la IA, mándate la lista '
            'por WhatsApp y ve al súper sin pasar dos veces por el mismo pasillo.'
        ),
    },
    17: {
        'eyebrow': 'Lección 17 · Herramientas Reales',
        'title': 'Resumen de Juntas en 60 Segundos',
        'subtitle': (
            'Pega la transcripción de tu junta y obtén un resumen con decisiones '
            'y acciones por responsable. Correo listo en menos de un minuto.'
        ),
        'duration_min': 30,
        'level': 'Práctica abierta, no requiere código',
        'objectives': [
            'Capturar la transcripción de una junta con las herramientas que ya usas.',
            'Estructurar un prompt fijo que siempre devuelva el mismo formato de resumen.',
            'Separar decisiones tomadas de acciones por responsable con fecha límite.',
            'Convertir el resumen en un correo profesional listo para enviar a tu equipo.',
        ],
        'sections': [
            {
                'h': '1. Capturar la transcripción de la junta',
                'body': (
                    'Para que la IA resuma, necesita texto. Tres caminos según '
                    'la herramienta que ya uses en tus juntas:'
                ),
                'bullets': [
                    'Zoom / Teams / Google Meet: activa la transcripción automática (existe en todas, solo se llama distinto). Al final exporta a texto.',
                    'Subtítulos en vivo: si la plataforma los muestra, cópialos al final o usa la extensión que los descarga.',
                    'Apps especializadas: Otter.ai, Fireflies o Tactiq generan transcripciones profesionales con búsqueda y exportación.',
                    'Notas manuales: si no hay transcripción, tus notas en bullet points también funcionan; la IA reconstruye el contexto.',
                ],
                'callout': {
                    'label': 'TIP DE PRIVACIDAD',
                    'text': (
                        'Antes de pegar la transcripción en la IA, recuerda la '
                        'Lección 11: si la junta tiene nombres reales o información '
                        'sensible, reemplázalos por iniciales o etiquetas antes de '
                        'compartir.'
                    ),
                },
            },
            {
                'h': '2. La plantilla del prompt fija',
                'body': (
                    'La clave es que la IA siempre te devuelva el mismo formato. '
                    'Así tu equipo se acostumbra a recibir resúmenes consistentes y '
                    'tú no reinventas el formato cada vez:'
                ),
                'callout': {
                    'label': 'PLANTILLA DEL PROMPT',
                    'text': (
                        'Te paso la transcripción de una junta de [tema] con '
                        '[participantes]. Resúmemelo así, con este formato exacto: '
                        '(1) CONTEXTO: 2 a 3 líneas explicando el porqué de la junta. '
                        '(2) DECISIONES TOMADAS: lista en bullets, una por línea. '
                        '(3) ACCIONES PENDIENTES: tabla con Responsable, Acción y '
                        'Fecha límite. (4) TEMAS ABIERTOS: bullets de lo que quedó '
                        'sin resolver. Sé conciso. Transcripción: [pega aquí].'
                    ),
                },
            },
            {
                'h': '3. Separar decisiones de acciones',
                'body': (
                    'El error más común al resumir juntas es mezclar lo que se '
                    'decidió con lo que se va a hacer. Son cosas distintas y deben '
                    'estar en columnas distintas del resumen:'
                ),
                'bullets': [
                    'Decisión = ya quedó claro qué se va a hacer (ej: "Lanzamos en septiembre, no agosto").',
                    'Acción pendiente = alguien tiene que hacer algo, con nombre y fecha (ej: "Carlos prepara el deck antes del viernes").',
                    'Tema abierto = quedó sin resolver y necesita otra conversación.',
                ],
                'callout': {
                    'label': 'IDEA CLAVE',
                    'text': (
                        'Si una acción pendiente no tiene responsable o fecha, '
                        'pídele a la IA que marque "Falta asignar". Eso es exactamente '
                        'lo que necesitas resolver al cerrar la junta.'
                    ),
                },
            },
            {
                'h': '4. Convertir el resumen en correo',
                'body': (
                    'El resumen de la IA es útil para ti. Para tu equipo, conviértelo '
                    'en un correo bien formateado. Un segundo prompt te lo entrega '
                    'listo para copiar y pegar en tu cliente de correo:'
                ),
                'numbered': [
                    ('Pasa el resumen y pide el correo', 'Dile a la IA: "Convierte el resumen anterior en un correo profesional para enviar al equipo. Tono cercano pero claro."'),
                    ('Revisa el saludo y la firma', 'La IA suele acertar; ajusta nombres si hace falta.'),
                    ('Confirma fechas y responsables', 'Antes de mandar, verifica que cada acción tiene nombre y fecha correcta.'),
                    ('Envía y archiva la transcripción', 'Guarda la transcripción original por si alguien cuestiona algo después.'),
                ],
            },
        ],
        'three_steps': [
            ('Captas la transcripción', 'Zoom, Meet, Teams, Otter o tus notas.'),
            ('La IA la resume con tu formato', 'Contexto, decisiones, acciones, temas abiertos.'),
            ('Envías el correo', 'El equipo recibe el resumen 60 segundos después.'),
        ],
        'quick_reference': [
            'Una transcripción es la materia prima; sin ella no hay resumen útil.',
            'La plantilla del prompt FIJA el formato; tu equipo se acostumbra a él.',
            'Decisión != acción != tema abierto. Las tres deben estar separadas.',
            'Si una acción no tiene responsable, marca "Falta asignar" y resuélvelo.',
            'Antes de pegar, revisa privacidad: oculta nombres si la junta es sensible.',
        ],
        'next_step': (
            'En tu próxima junta, activa la transcripción automática. Al '
            'terminar, copia el texto, pega en la plantilla y mándate el '
            'resumen a ti mismo. La primera vez te toma un minuto extra; '
            'la tercera ya es automático.'
        ),
    },
    18: {
        'eyebrow': 'Lección 18 · Herramientas Reales',
        'title': 'Invitación Digital de Cumpleaños o Boda',
        'subtitle': (
            'Describe tu evento a la IA y obtén una invitación HTML hermosa, '
            'lista para subir gratis y compartir por WhatsApp.'
        ),
        'duration_min': 35,
        'level': 'Práctica abierta, complementa la Lección 13',
        'objectives': [
            'Preparar el brief completo del evento antes de pedir la invitación a la IA.',
            'Generar un archivo HTML único con animaciones y diseño mobile-first.',
            'Guardar y abrir tu invitación en el navegador sin instalar nada extra.',
            'Publicar gratis en Netlify Drop sin necesidad de crear cuenta.',
        ],
        'sections': [
            {
                'h': '1. El brief de tu evento',
                'body': (
                    'Una invitación no necesita arte, necesita información clara. '
                    'Antes de escribir el prompt, ten estos cinco datos a la mano. '
                    'Si te falta uno, la invitación se siente incompleta:'
                ),
                'bullets': [
                    'Tipo de evento (boda, XV años, cumpleaños, baby shower, graduación).',
                    'Nombre del festejado o de los festejados.',
                    'Fecha y hora completas (día, mes, año y hora exacta).',
                    'Lugar con dirección y, si aplica, un link a Google Maps.',
                    'Estilo y paleta de colores (elegante, minimalista, festivo, con qué colores principales).',
                ],
            },
            {
                'h': '2. Genera tu invitación con un solo prompt',
                'body': (
                    'Pasa los cinco datos del brief al prompt y pide un archivo '
                    'único. Esa estructura te ahorra ir y venir con correcciones:'
                ),
                'callout': {
                    'label': 'PLANTILLA DEL PROMPT',
                    'text': (
                        'Soy un usuario sin experiencia técnica. Quiero un archivo '
                        'HTML completo con CSS integrado para una invitación de '
                        '[tipo de evento] para [nombre]. Fecha: [fecha y hora]. '
                        'Lugar: [lugar con dirección], link [maps si aplica]. '
                        'Estilo [elegante / festivo / minimalista]. Paleta '
                        '[colores]. Incluye animación fade-in al cargar, un '
                        'countdown si la fecha está a más de una semana, y dos '
                        'botones RSVP (asistiré / no podré) que abran WhatsApp '
                        'a mi número [tu numero]. Mobile-first. Dame todo en un '
                        'solo archivo.'
                    ),
                },
            },
            {
                'h': '3. Guardar como archivo .html',
                'body': (
                    'Igual que en las lecciones 12 y 13, el flujo de uso es de '
                    'tres pasos. La diferencia aquí es que conviene nombrarla '
                    'con un nombre fácil de mandar:'
                ),
                'numbered': [
                    ('Crea el archivo', 'En VS Code o Bloc de notas: archivo nuevo, "Guardar como" con la extensión .html.'),
                    ('Llámalo con sentido', 'invitacion-boda-ana.html, no archivo1.html. El nombre se ve en la URL después.'),
                    ('Ábrelo con doble click', 'Se abre directo en tu navegador. Confirma que se ve bien en celular: F12, modo móvil, prueba.'),
                ],
                'callout': {
                    'label': 'TIP',
                    'text': (
                        'En el navegador, F12 abre las herramientas de desarrollador. '
                        'Hay un ícono de celular en la esquina superior izquierda; '
                        'haz click ahí y verás tu invitación como la verán tus '
                        'invitados desde WhatsApp.'
                    ),
                },
            },
            {
                'h': '4. Publicar gratis con Netlify Drop',
                'body': (
                    'Mandar un archivo .html por WhatsApp funciona, pero un link '
                    'web es mucho más profesional. Netlify Drop publica sin que '
                    'tengas que crear cuenta:'
                ),
                'numbered': [
                    ('Abre app.netlify.com/drop', 'Es una página simple con una zona para soltar archivos.'),
                    ('Arrastra tu archivo .html', 'Lo subes con drag and drop directamente desde tu carpeta.'),
                    ('Recibe una URL pública', 'Te dan una URL aleatoria del tipo "https://gentle-fox-123.netlify.app". Lista para compartir.'),
                    ('Comparte por WhatsApp', 'Pega la URL en el grupo de invitados. Cada quien la abre directo en su navegador.'),
                ],
                'callout': {
                    'label': 'IDEA CLAVE',
                    'text': (
                        'Si quieres una URL más bonita (algo.com/nuestraboda) puedes '
                        'crear cuenta gratis en Netlify y cambiar el subdominio. '
                        'Para una sola invitación no vale la pena el paso extra.'
                    ),
                },
            },
        ],
        'three_steps': [
            ('Llenas el brief', 'Tipo, nombre, fecha, lugar, estilo, colores.'),
            ('La IA construye el HTML', 'Animaciones, RSVP a WhatsApp, mobile-first.'),
            ('Tú publicas el link', 'Netlify Drop te da una URL pública en segundos.'),
        ],
        'quick_reference': [
            'Brief con 5 datos antes de escribir el prompt; nada de improvisar.',
            'Nombre del archivo con sentido: invitacion-tipo-nombre.html.',
            'F12 + modo móvil revisa cómo se ve en celular antes de mandar.',
            'Netlify Drop publica gratis y sin cuenta en https://app.netlify.com/drop.',
            'RSVP simple = botones que abren WhatsApp; no necesitas base de datos.',
        ],
        'next_step': (
            'Piensa en un evento real que organices este año. Junta los cinco '
            'datos del brief, llena la plantilla del prompt y pide tu '
            'invitación a la IA. Súbela a Netlify Drop, manda el link a tres '
            'personas y confirma que el RSVP por WhatsApp funciona.'
        ),
    },
    # v3.47: Lessons 19-21. Completes the curated lesson library (21/21).
    19: {
        'eyebrow': 'Lección 19 · Herramientas Reales',
        'title': 'Catálogo de Productos para WhatsApp (con Hoja de Datos)',
        'subtitle': (
            'Organiza tus productos en una hoja simple, la IA arma el catálogo '
            'HTML responsivo y tú lo publicas gratis en internet.'
        ),
        'duration_min': 45,
        'level': 'Práctica para emprendedores con productos fotografiados',
        'objectives': [
            'Organizar tu inventario en una hoja sencilla con las 4 columnas que la IA necesita.',
            'Preparar una carpeta de fotos con nombres que coinciden con la hoja.',
            'Pedirle a la IA un catálogo HTML responsivo en un solo prompt completo.',
            'Publicar gratis en Netlify Drop y compartir el link por WhatsApp y redes.',
        ],
        'sections': [
            {
                'h': '1. La hoja de productos y la carpeta de fotos',
                'body': (
                    'Para que la IA arme un catálogo sin inventarse datos, necesita '
                    'una hoja estructurada. No tiene que ser Excel sofisticado: una '
                    'hoja de Google Sheets o un archivo de texto con columnas '
                    'separadas por comas (CSV) funciona igual:'
                ),
                'bullets': [
                    'Nombre del producto: una línea por producto, claro y corto.',
                    'Precio en MXN: solo el número, sin símbolos extra.',
                    'Foto: nombre del archivo de imagen (ej: collar_perla.jpg).',
                    'Descripción: máximo dos líneas, lo que diferencia el producto.',
                ],
                'callout': {
                    'label': 'IDEA CLAVE',
                    'text': (
                        'Las fotos van en una carpeta llamada "fotos" junto al '
                        'archivo HTML. El nombre del archivo de imagen en la hoja '
                        'debe coincidir EXACTO con el nombre en la carpeta, '
                        'incluyendo mayúsculas y la extensión.'
                    ),
                },
            },
            {
                'h': '2. El prompt para el catálogo',
                'body': (
                    'Pega la hoja entera dentro del prompt. La IA usa esos datos '
                    'directamente para generar las tarjetas, sin inventarse '
                    'nombres ni precios:'
                ),
                'callout': {
                    'label': 'PLANTILLA DEL PROMPT',
                    'text': (
                        'Soy [tipo de negocio]. Quiero un archivo HTML completo '
                        'con CSS integrado para mi catálogo. Aquí están mis '
                        'productos en CSV: [pega tu hoja]. Las fotos están en una '
                        'carpeta llamada "fotos" junto al HTML. Cada tarjeta debe '
                        'tener foto, nombre, precio en grande, descripción y un '
                        'botón "Pedir por WhatsApp" que abra wa.me/52[mi número] '
                        'con el mensaje "Hola, me interesa [nombre del producto]". '
                        'Mobile-first, paleta [tus colores]. Dame todo en un solo '
                        'archivo.'
                    ),
                },
            },
            {
                'h': '3. Botones WhatsApp con mensaje por producto',
                'body': (
                    'El detalle que cierra la venta es que cada botón mencione '
                    'el producto exacto. La IA genera los links wa.me uno por '
                    'uno usando los datos de tu hoja:'
                ),
                'numbered': [
                    ('Formato del link', 'https://wa.me/52[10 digitos] sin espacios. El 52 es México.'),
                    ('Mensaje pre-escrito', '?text=Hola%2C%20me%20interesa%20[producto]. Los espacios se codifican como %20.'),
                    ('Una variante por producto', 'La IA genera un link distinto por tarjeta. No hay un solo botón global.'),
                    ('Verifica antes de publicar', 'Abre el HTML, da click en 3 productos al azar y confirma que el chat se abre con el mensaje correcto.'),
                ],
                'callout': {
                    'label': 'TIP DE VENTA',
                    'text': (
                        'Si tu negocio tiene varios vendedores, agrega al final '
                        'del mensaje el código del vendedor: "Hola, me interesa '
                        '[producto] (V-AN)". Así sabes a qué vendedor referir el '
                        'pedido sin preguntar.'
                    ),
                },
            },
            {
                'h': '4. Publicar gratis con Netlify Drop',
                'body': (
                    'Tener el archivo y la carpeta de fotos en tu computadora no '
                    'sirve si no tienes link público. Netlify Drop publica el '
                    'paquete completo sin que tengas que crear cuenta:'
                ),
                'numbered': [
                    ('Junta archivo + fotos en una carpeta', 'index.html en la raíz, una carpeta "fotos" al lado.'),
                    ('Comprime todo en un .zip', 'Click derecho sobre la carpeta, "Comprimir" o "Send to ZIP".'),
                    ('Sube a app.netlify.com/drop', 'Arrastra el .zip a la zona de drop. Netlify descomprime y publica.'),
                    ('Comparte la URL pública', 'Te da una URL aleatoria estilo gentle-fox-123.netlify.app. Lista para WhatsApp, Instagram, redes.'),
                    ('Actualiza cuando agregues productos', 'Reedita la hoja, pide a la IA un nuevo HTML, arrastra el zip de nuevo. Netlify reemplaza el sitio.'),
                ],
            },
        ],
        'three_steps': [
            ('Organizas tus productos', 'Hoja con 4 columnas + carpeta de fotos al lado.'),
            ('La IA arma el catálogo', 'HTML responsivo con botones wa.me por producto.'),
            ('Tú publicas en Netlify Drop', 'URL pública para compartir donde vendes.'),
        ],
        'quick_reference': [
            'Hoja con 4 columnas: nombre, precio, foto, descripción.',
            'Las fotos van en una carpeta "fotos" junto al HTML; nombres exactos.',
            'Cada botón wa.me lleva el nombre del producto en el mensaje.',
            'Netlify Drop publica el zip (HTML + carpeta) sin necesidad de cuenta.',
            'Para actualizar, vuelves a arrastrar un zip nuevo; reemplaza el sitio.',
        ],
        'next_step': (
            'Haz una hoja con tus 8 productos más vendidos: nombre, precio, '
            'foto, descripción. Junta las fotos en una carpeta. Llena la '
            'plantilla del prompt y pide a la IA tu catálogo. Sube el zip a '
            'Netlify Drop y pega el link en tu Instagram y tu WhatsApp.'
        ),
    },
    20: {
        'eyebrow': 'Lección 20 · Herramientas Reales',
        'title': 'Reescribe tu Correo: del Enojado al Profesional',
        'subtitle': (
            'Escribes el correo difícil como te sale del corazón, la IA lo '
            'reescribe profesional sin perder tu punto. Sin código, solo prompts.'
        ),
        'duration_min': 25,
        'level': 'Práctica abierta, no requiere código',
        'objectives': [
            'Escribir un "borrador honesto" sin filtros, exactamente como te sale.',
            'Pedirle a la IA tres versiones en tonos distintos (conciliador, firme, urgente).',
            'Revisar el resultado en voz alta antes de mandarlo para detectar falsedades.',
            'Aplicar la técnica a los correos que más te cuestan en el día a día.',
        ],
        'sections': [
            {
                'h': '1. El borrador honesto',
                'body': (
                    'La trampa al escribir un correo difícil es intentar ser '
                    'profesional desde la primera línea. Acabas paralizado o '
                    'mandas algo tibio. El truco: escribe primero como te sale, '
                    'sin filtro, como si fueras a hablar con un amigo. La IA se '
                    'encarga del filtro después:'
                ),
                'bullets': [
                    'Empieza con qué pasó realmente, en tus palabras.',
                    'Di lo que sentiste o pensaste, aunque sea fuerte.',
                    'Cierra con qué quieres que ocurra ahora.',
                    'No edites. La IA va a reescribirlo de cualquier forma.',
                ],
                'callout': {
                    'label': 'IDEA CLAVE',
                    'text': (
                        'Si el borrador honesto te incomoda al releerlo, vas por '
                        'buen camino. Esa intensidad es la que necesita la IA '
                        'para entender qué buscas. Un borrador correcto y aburrido '
                        'produce un correo correcto y aburrido.'
                    ),
                },
            },
            {
                'h': '2. Pídele a la IA tres versiones',
                'body': (
                    'En vez de una versión, pide tres con tonos diferentes. '
                    'Comparar te ayuda a elegir cuál ajusta mejor a la situación '
                    'sin tener que decidir el tono antes de leer:'
                ),
                'callout': {
                    'label': 'PLANTILLA DEL PROMPT',
                    'text': (
                        'Te paso un borrador honesto de un correo que necesito '
                        'mandar a [persona]. Es para [situación]. Reescríbelo en '
                        'tres versiones profesionales: (A) tono conciliador y '
                        'empático, (B) tono firme y directo, (C) tono urgente '
                        'con consecuencias claras. Mantén mi punto exacto y mis '
                        'plazos. No inventes datos que no estén en mi borrador. '
                        'Borrador: [pega aquí].'
                    ),
                },
            },
            {
                'h': '3. Léelo en voz alta antes de mandar',
                'body': (
                    'La IA suena bien por escrito pero a veces inventa detalles '
                    'que no le diste. Leer en voz alta es la prueba más rápida '
                    'para detectar dos problemas comunes:'
                ),
                'numbered': [
                    ('Falsedades', 'Cualquier dato concreto (fechas, montos, nombres) que tú no diste, lo borras o lo sustituyes.'),
                    ('Tono falso', 'Si suena demasiado afectado para tu estilo real, ajustas para que se parezca más a como tú hablas.'),
                    ('Cierre sin acción', 'Confirma que el correo termina con una pregunta o un plazo, no solo "Saludos".'),
                    ('Firma y asunto', 'Agrega tu firma y revisa que el asunto sea claro antes de pegar al cliente de correo.'),
                ],
                'callout': {
                    'label': 'MUY IMPORTANTE',
                    'text': (
                        'La IA puede inventar contexto cuando no le diste suficiente. '
                        'Si tu correo dice "como discutimos el viernes" y tú no '
                        'dijiste eso, bórralo. Mandar un correo con una mentira '
                        'pequeña te cuesta más de lo que te ahorra el atajo.'
                    ),
                },
            },
            {
                'h': '4. Cuándo aplicarlo',
                'body': (
                    'Esta técnica brilla en los correos que más te cuestan. La '
                    'inversión de tiempo (5 minutos extra) compensa cuando el '
                    'tono mal puesto te cuesta una venta, un cliente o una '
                    'relación profesional:'
                ),
                'bullets': [
                    'Quejas legítimas a un proveedor que no responde.',
                    'Negarle un descuento a un cliente sin perderlo.',
                    'Pedir un aumento o un cambio de rol al jefe.',
                    'Renunciar con elegancia sin quemar puentes.',
                    'Cobrar una factura vencida sin sonar agresivo.',
                ],
            },
        ],
        'three_steps': [
            ('Escribes el borrador honesto', 'Sin filtros, como te sale del corazón.'),
            ('La IA te da tres versiones', 'Conciliador, firme, urgente. Eliges la mejor.'),
            ('Tú revisas y mandas', 'En voz alta, sin falsedades, con firma.'),
        ],
        'quick_reference': [
            'No empieces "profesional"; empieza "honesto". La IA filtra después.',
            'Pide tres versiones con tonos distintos para comparar antes de elegir.',
            'Lee en voz alta antes de mandar. Detecta falsedades y tono falso.',
            'La IA puede inventar; cualquier dato concreto que no diste, bórralo.',
            'El cierre necesita acción: una pregunta o un plazo, no solo "Saludos".',
        ],
        'next_step': (
            'Identifica el correo difícil que has estado posponiendo. Escribe '
            'el borrador honesto en 60 segundos, sin censura. Pide las tres '
            'versiones, elige la que mejor ajusta, léela en voz alta y mándala '
            'antes de cerrar el día.'
        ),
    },
    21: {
        'eyebrow': 'Lección 21 · Trabajo Profesional',
        'title': 'Git y GitHub con IA: Control de Versiones para Proyectos Serios',
        'subtitle': (
            'Guarda, versiona y colabora en tu código sin perder trabajo, con '
            'la IA como copiloto y GitHub como respaldo profesional.'
        ),
        'duration_min': 40,
        'level': 'Trabajo profesional, después de las 10 lecciones de fundamentos',
        'objectives': [
            'Instalar Git y conectar tu cuenta de GitHub en una sola sesión.',
            'Dominar los 5 comandos que vas a usar todos los días.',
            'Entender el flujo profesional de branches y pull requests para no romper código que funciona.',
            'Configurar .gitignore para nunca subir API keys, credenciales o datos de clientes a un repositorio público.',
        ],
        'sections': [
            {
                'h': '1. Instalar Git y conectar GitHub',
                'body': (
                    'Git es la herramienta que guarda versiones de tu código '
                    'localmente. GitHub es donde subes esas versiones para '
                    'tenerlas en la nube y compartirlas con tu equipo. Las '
                    'configuras una sola vez:'
                ),
                'numbered': [
                    ('Instala Git', 'Descarga de git-scm.com (Windows) o brew install git (Mac). Es gratis.'),
                    ('Configura tu identidad', 'git config --global user.name "Tu Nombre" y user.email "tu@correo.com" en la terminal.'),
                    ('Crea cuenta en github.com', 'Es gratis. Usa el mismo correo que pusiste en git config.'),
                    ('Genera un Personal Access Token', 'En Settings, Developer settings, Personal access tokens. Lo usas como contraseña al hacer push.'),
                ],
                'callout': {
                    'label': 'TIP',
                    'text': (
                        'Guarda el Personal Access Token en tu gestor de '
                        'contraseñas. GitHub solo te lo muestra una vez al '
                        'crearlo. Si lo pierdes, vas a tener que generar otro.'
                    ),
                },
            },
            {
                'h': '2. Los 5 comandos diarios',
                'body': (
                    'Hay decenas de comandos en Git pero solo cinco te resuelven '
                    'el 95% del trabajo. Domínalos primero, los demás aparecen '
                    'cuando los necesites:'
                ),
                'numbered': [
                    ('git init', 'Convierte una carpeta en repositorio. Solo la primera vez por proyecto.'),
                    ('git status', 'Te dice qué cambió desde el último guardado. Lo corres todo el tiempo.'),
                    ('git add .', 'Marca todos los cambios para incluirlos en el siguiente guardado.'),
                    ('git commit -m "mensaje"', 'Guarda los cambios marcados con un mensaje que describe qué cambió.'),
                    ('git push', 'Sube los commits a GitHub para que queden respaldados y visibles.'),
                ],
                'callout': {
                    'label': 'IDEA CLAVE',
                    'text': (
                        'Pídele a la IA mensajes de commit profesionales: '
                        '"Convierte estos cambios en un mensaje de commit con '
                        'formato Conventional Commits". Te devuelve algo como '
                        '"feat(login): agrega validación de correo".'
                    ),
                },
            },
            {
                'h': '3. Flujo profesional: branches y pull requests',
                'body': (
                    'Trabajar directo sobre la rama principal (main) es como '
                    'editar el archivo original sin guardar copia. Los '
                    'profesionales trabajan en branches y abren pull requests '
                    'para revisar antes de fusionar:'
                ),
                'numbered': [
                    ('Crea una branch nueva', 'git checkout -b feature/nombre-corto. Trabajas ahí, no tocas main.'),
                    ('Trabajas y haces commits', 'add + commit + push, pero a tu branch. Main sigue intacto.'),
                    ('Abres un Pull Request en GitHub', 'Botón "New pull request" en GitHub. Describes qué cambia y por qué.'),
                    ('Revisa la IA por ti', 'Pega el diff a la IA y pregúntale si hay errores obvios antes de pedir review humano.'),
                    ('Fusionas con merge', 'Cuando aprueban, click en "Merge pull request". Main absorbe tu trabajo.'),
                ],
            },
            {
                'h': '4. Seguridad: qué nunca subir',
                'body': (
                    'GitHub indexa repositorios públicos en buscadores. Bots '
                    'escanean estos repositorios constantemente buscando '
                    'credenciales filtradas. Antes de tu primer push, configura '
                    'esto:'
                ),
                'bullets': [
                    'Crea un archivo .gitignore en la raíz del proyecto.',
                    'Agrega estas líneas mínimas: .env, *.key, secrets.json, credentials.json, *.log.',
                    'Si usas Python: agrega también __pycache__/, *.pyc, venv/, .venv/.',
                    'Si compartiste datos reales en un Excel: agrega ese archivo o usa la carpeta /datos en .gitignore.',
                    'Si subiste una API key por error: revócala inmediatamente, NO basta con borrarla del próximo commit.',
                ],
                'callout': {
                    'label': 'MUY IMPORTANTE',
                    'text': (
                        'Antes de hacer git push, corre git status y revisa la '
                        'lista. Si ves un archivo que tiene contraseñas, API '
                        'keys o datos de clientes, CANCELA el push, ajusta '
                        '.gitignore y vuelve a empezar. Lo que entra al historial '
                        'de Git queda ahí aunque lo borres después.'
                    ),
                },
            },
        ],
        'three_steps': [
            ('Trabajas en una branch', 'Tu nombre de feature, no tocas main.'),
            ('La IA escribe el commit', 'Mensaje profesional con Conventional Commits.'),
            ('Tú abres el pull request', 'GitHub revisa y fusionas cuando esté listo.'),
        ],
        'quick_reference': [
            'Los 5 comandos: init, status, add, commit, push.',
            'Tu identidad: git config --global user.name + user.email (una vez).',
            'GitHub te pide Personal Access Token en lugar de contraseña.',
            'Nunca trabajes directo en main; siempre branch + pull request.',
            '.gitignore con .env, *.key, credentials.json antes del primer push.',
        ],
        'next_step': (
            'Crea un repositorio nuevo en GitHub para uno de los proyectos que '
            'ya hiciste en el curso. Configura .gitignore primero, haz git '
            'init, add, commit y push. Después abre una branch y haz un cambio '
            'pequeño con pull request. Ese es el flujo que vas a usar el resto '
            'de tu carrera.'
        ),
    },
}


def _build_styles():
    base = getSampleStyleSheet()
    return {
        'Eyebrow': ParagraphStyle(
            'Eyebrow', parent=base['Normal'],
            fontName='Helvetica-Bold', fontSize=9, leading=12,
            textColor=ACCENT_600, spaceAfter=6,
        ),
        'H1': ParagraphStyle(
            'H1', parent=base['Heading1'],
            fontName='Helvetica-Bold', fontSize=26, leading=32,
            textColor=SLATE_900, spaceAfter=8,
        ),
        'Subtitle': ParagraphStyle(
            'Subtitle', parent=base['BodyText'],
            fontName='Helvetica', fontSize=12, leading=18,
            textColor=SLATE_600, spaceAfter=18,
        ),
        'H2': ParagraphStyle(
            'H2', parent=base['Heading2'],
            fontName='Helvetica-Bold', fontSize=15, leading=20,
            textColor=SLATE_900, spaceBefore=18, spaceAfter=8,
        ),
        'H3White': ParagraphStyle(
            'H3White', parent=base['Heading3'],
            fontName='Helvetica-Bold', fontSize=14, leading=18,
            textColor=WHITE, spaceAfter=4,
        ),
        'Body': ParagraphStyle(
            'Body', parent=base['BodyText'],
            fontName='Helvetica', fontSize=10.5, leading=15,
            textColor=SLATE_700, alignment=TA_LEFT, spaceAfter=8,
        ),
        'BodyWhite': ParagraphStyle(
            'BodyWhite', parent=base['BodyText'],
            fontName='Helvetica', fontSize=10.5, leading=15,
            textColor=SLATE_200, spaceAfter=6,
        ),
        'Bullet': ParagraphStyle(
            'Bullet', parent=base['BodyText'],
            fontName='Helvetica', fontSize=10.5, leading=15,
            textColor=SLATE_700,
            leftIndent=18, bulletIndent=4, spaceAfter=4,
        ),
        'CalloutLabel': ParagraphStyle(
            'CalloutLabel', parent=base['Normal'],
            fontName='Helvetica-Bold', fontSize=8.5, leading=11,
            textColor=ACCENT_700, spaceAfter=4,
        ),
        'CalloutBody': ParagraphStyle(
            'CalloutBody', parent=base['BodyText'],
            fontName='Helvetica', fontSize=10.5, leading=15,
            textColor=SLATE_800,
        ),
        'CardName': ParagraphStyle(
            'CardName', parent=base['Normal'],
            fontName='Helvetica-Bold', fontSize=12, leading=15,
            textColor=BRAND_700, spaceAfter=2,
        ),
        'CardMaker': ParagraphStyle(
            'CardMaker', parent=base['Normal'],
            fontName='Helvetica', fontSize=8.5, leading=11,
            textColor=SLATE_500, spaceAfter=6,
        ),
        'CardDesc': ParagraphStyle(
            'CardDesc', parent=base['BodyText'],
            fontName='Helvetica', fontSize=9.5, leading=13,
            textColor=SLATE_700,
        ),
        'StepNumber': ParagraphStyle(
            'StepNumber', parent=base['Normal'],
            fontName='Helvetica-Bold', fontSize=22, leading=24,
            textColor=ACCENT_500, alignment=TA_CENTER,
        ),
        'StepTitle': ParagraphStyle(
            'StepTitle', parent=base['Normal'],
            fontName='Helvetica-Bold', fontSize=11, leading=14,
            textColor=SLATE_900, alignment=TA_CENTER, spaceAfter=2,
        ),
        'StepBody': ParagraphStyle(
            'StepBody', parent=base['Normal'],
            fontName='Helvetica', fontSize=9, leading=12,
            textColor=SLATE_600, alignment=TA_CENTER,
        ),
        'MetaLabel': ParagraphStyle(
            'MetaLabel', parent=base['Normal'],
            fontName='Helvetica-Bold', fontSize=8, leading=10,
            textColor=BRAND_700,
        ),
        'MetaValue': ParagraphStyle(
            'MetaValue', parent=base['Normal'],
            fontName='Helvetica', fontSize=10, leading=13,
            textColor=SLATE_900,
        ),
    }


# =============================================================================
# v3.43 — Drawn icon library
# -----------------------------------------------------------------------------
# Helvetica's WinAnsi encoding does not include emoji or many Unicode pictograph
# glyphs (✓ ★ ⚠ etc.), so we render icons as vector shapes via reportlab's
# `graphics.shapes`. Each helper returns a `Drawing` flowable sized for inline
# use in a Table cell. The shapes vector-scale, so they stay crisp at any
# zoom and never look pixelated like an embedded raster icon would.
# =============================================================================

def _icon_numbered_circle(n, size=24, fill=BRAND_600, text_color=WHITE,
                          font_size=11):
    """Solid circular badge with a centered number. Used as a "step chip" on
    numbered lists (1, 2, 3, …) and section-header chips.
    """
    d = Drawing(size, size)
    d.add(Circle(size / 2, size / 2, size / 2,
                 fillColor=fill, strokeColor=None))
    label = String(size / 2, size / 2 - font_size / 3, str(n))
    label.fontName = 'Helvetica-Bold'
    label.fontSize = font_size
    label.fillColor = text_color
    label.textAnchor = 'middle'
    d.add(label)
    return d


def _icon_rounded_square_glyph(glyph, size=22, fill=BRAND_600, text_color=WHITE,
                               font_size=12):
    """Rounded square with a centered single-character glyph (i, !, ?, ✓ via
    Latin-1 substitute, etc.). Used for callout label chips so each callout
    kind reads at a glance.
    """
    d = Drawing(size, size)
    d.add(Rect(0, 0, size, size, rx=4, ry=4,
               fillColor=fill, strokeColor=None))
    label = String(size / 2, size / 2 - font_size / 3, glyph)
    label.fontName = 'Helvetica-Bold'
    label.fontSize = font_size
    label.fillColor = text_color
    label.textAnchor = 'middle'
    d.add(label)
    return d


def _icon_checkmark_circle(size=14, fill=GREEN_600, stroke_color=WHITE,
                           stroke_width=2):
    """Solid circle with a drawn checkmark stroke. Used for objective bullets
    and the "Resumen visual" recap so checkmarks render reliably without
    relying on a Unicode glyph that Helvetica may not have.
    """
    d = Drawing(size, size)
    d.add(Circle(size / 2, size / 2, size / 2,
                 fillColor=fill, strokeColor=None))
    # Two-segment polyline tracing a checkmark. The Y axis grows upward in
    # PDF coords so we flip the natural top-to-bottom mental model.
    pts = [
        size * 0.30, size * 0.52,   # left tip
        size * 0.45, size * 0.34,   # bottom of V
        size * 0.72, size * 0.65,   # right tip
    ]
    d.add(PolyLine(pts, strokeColor=stroke_color, strokeWidth=stroke_width,
                   strokeLineCap=1, strokeLineJoin=1))
    return d


# Map callout label keywords to (glyph, fill, text color). The renderer uses
# the label's leading uppercase words to pick an icon; an unknown label falls
# back to a brand "i" chip. This is what gives each callout its own visual
# personality (idea = brand-blue lightbulb stand-in, warning = amber !, etc.).
_CALLOUT_ICON_MAP = {
    'IDEA': ('i', BRAND_600, WHITE),
    'PLANTILLA': ('T', PURPLE_500, WHITE),
    'MUY IMPORTANTE': ('!', colors.HexColor('#dc2626'), WHITE),  # red-600
    'IMPORTANTE': ('!', colors.HexColor('#dc2626'), WHITE),
    'SI ALGO FALLA': ('?', colors.HexColor('#d97706'), WHITE),    # amber-600
    'TIP': ('+', GREEN_600, WHITE),
    'RECUERDA': ('+', GREEN_600, WHITE),
}


def _resolve_callout_icon(label):
    """Pick an icon spec for a callout label string. Falls back to brand 'i'."""
    upper = (label or '').upper()
    for keyword, spec in _CALLOUT_ICON_MAP.items():
        if upper.startswith(keyword):
            return spec
    return ('i', BRAND_600, WHITE)


class _HRule(Flowable):
    """Thin horizontal rule with a small centered brand dot. Used as a
    visual divider between major sections of the lesson body.
    """
    def __init__(self, width, color=BRAND_200, dot_color=BRAND_600):
        super().__init__()
        self.width = width
        self.height = 6  # total flowable height
        self.color = color
        self.dot_color = dot_color

    def wrap(self, avail_w, avail_h):
        return (self.width, self.height)

    def draw(self):
        c = self.canv
        # Thin rule across the full width
        c.setStrokeColor(self.color)
        c.setLineWidth(0.5)
        y = self.height / 2
        c.line(0, y, self.width, y)
        # Centered brand-colored dot (3pt radius) on top of the rule
        c.setFillColor(self.dot_color)
        c.setStrokeColor(self.dot_color)
        c.circle(self.width / 2, y, 2.2, fill=1, stroke=0)


def _logo_image_reader():
    """Return an ImageReader for the white-on-dark wordmark used in the
    header band. Falls back to None so the header degrades to text-only
    if the static asset is missing.
    """
    logo_path = os.path.join(
        settings.BASE_DIR, 'static', 'images', 'yocodemx.png',
    )
    if not os.path.exists(logo_path):
        return None
    try:
        return ImageReader(logo_path)
    except Exception:
        return None


def draw_pdf_chrome(canvas, doc, *,
                    tagline='Guía de la lección · Material descargable',
                    footer_text=None):
    """v3.51: parameterized per-page chrome.

    Draws the canonical Equinox Finance PDF header band (slate-900 + 3pt brand
    underline + logo on the left + tagline on the right) and the small
    centered footer. Both `tagline` and `footer_text` are customizable so
    different PDF types (lesson guides, proposals, future invoices) can
    share the visual contract while showing their own context.

    `footer_text` accepts a single `{page}` placeholder which is
    substituted with `doc.page`. If None, the default lesson footer is
    used. This is intentionally a public helper (no leading underscore)
    so apps/landing/proposal_pdf.py and any future generator can import
    it directly. See pdf_desing.md §4 for the visual contract.
    """
    canvas.saveState()

    page_w, page_h = letter
    band_h = 0.55 * inch

    # Slate-900 band
    canvas.setFillColor(SLATE_900)
    canvas.rect(0, page_h - band_h, page_w, band_h, stroke=0, fill=1)

    # Brand-blue underline (3pt)
    canvas.setFillColor(BRAND_600)
    canvas.rect(0, page_h - band_h - 3, page_w, 3, stroke=0, fill=1)

    # Logo (image preferred, text fallback)
    logo = _logo_image_reader()
    if logo is not None:
        try:
            iw, ih = logo.getSize()
            target_w = 110  # points
            aspect = ih / iw
            target_h = target_w * aspect
            # Vertically center inside the band
            ly = page_h - band_h + (band_h - target_h) / 2
            canvas.drawImage(
                logo, 0.55 * inch, ly,
                width=target_w, height=target_h,
                preserveAspectRatio=True, mask='auto',
            )
        except Exception:
            logo = None
    if logo is None:
        canvas.setFillColor(WHITE)
        canvas.setFont('Helvetica-Bold', 16)
        canvas.drawString(0.6 * inch, page_h - 0.35 * inch, 'Equinox Finance')

    # Right-side tagline
    canvas.setFillColor(BRAND_100)
    canvas.setFont('Helvetica', 9)
    canvas.drawRightString(
        page_w - 0.6 * inch, page_h - 0.34 * inch,
        tagline,
    )

    # Footer
    if footer_text is None:
        footer_text = 'yocode.mx  ·  Construye lo que sea con IA  ·  Página {page}'
    canvas.setFillColor(SLATE_400)
    canvas.setFont('Helvetica', 8)
    canvas.drawCentredString(
        page_w / 2, 0.4 * inch,
        footer_text.format(page=doc.page),
    )

    canvas.restoreState()


def _draw_header_footer(canvas, doc):
    """Lesson-PDF wrapper around `draw_pdf_chrome` using the lesson-specific
    tagline + footer text. Kept as a separate symbol so the existing
    `onFirstPage=_draw_header_footer` registrations in render_lesson_guide_pdf
    don't need to change.
    """
    draw_pdf_chrome(canvas, doc)


def _meta_pill_row(styles, duration_min, level):
    """Mini chip row under the H1: duration + level + brand badge."""
    data = [[
        Paragraph(f'<b>{duration_min} min</b>', styles['MetaValue']),
        Paragraph(level, styles['MetaValue']),
        Paragraph('Equinox Finance', styles['MetaValue']),
    ]]
    t = Table(data, colWidths=[1.4 * inch, 3.4 * inch, 2.0 * inch])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, 0), BRAND_50),
        ('BACKGROUND', (1, 0), (1, 0), SLATE_50),
        ('BACKGROUND', (2, 0), (2, 0), ACCENT_50),
        ('TEXTCOLOR', (0, 0), (0, 0), BRAND_700),
        ('TEXTCOLOR', (1, 0), (1, 0), SLATE_700),
        ('TEXTCOLOR', (2, 0), (2, 0), ACCENT_700),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('ROUNDEDCORNERS', [8, 8, 8, 8]),
    ]))
    return t


def _objectives_card(styles, objectives):
    """Brand-50 card listing 'Lo que vas a aprender'.

    v3.43: each objective opens with a drawn green checkmark circle (vector
    shape, not a Unicode glyph) so the icon renders reliably across viewers.
    """
    label_style = ParagraphStyle(
        'ObjectivesLabel', fontName='Helvetica-Bold', fontSize=9, leading=12,
        textColor=BRAND_700, spaceAfter=2,
    )
    obj_style = ParagraphStyle(
        'ObjectiveBullet', fontName='Helvetica', fontSize=10.5, leading=15,
        textColor=SLATE_700,
    )

    obj_rows = [
        [_icon_checkmark_circle(size=14), Paragraph(obj, obj_style)]
        for obj in objectives
    ]
    inner_grid = Table(
        obj_rows,
        colWidths=[20, 6.0 * inch],
        style=TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
            ('LEFTPADDING', (1, 0), (1, -1), 8),
        ]),
    )

    return Table(
        [[Paragraph('LO QUE VAS A APRENDER', label_style)], [inner_grid]],
        colWidths=[6.9 * inch],
        style=TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), BRAND_50),
            ('BOX', (0, 0), (-1, -1), 1.5, BRAND_200),
            ('LINEBEFORE', (0, 0), (0, 0), 4, BRAND_600),
            ('TOPPADDING', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('LEFTPADDING', (0, 0), (-1, -1), 18),
            ('RIGHTPADDING', (0, 0), (-1, -1), 14),
        ]),
    )


def _section_header(number, title):
    """Section H2 with a numbered brand chip on the left + title on the
    right. The leading "1. " prefix in `title` (if any) is stripped because
    the chip already shows the number.
    """
    import re
    clean_title = re.sub(r'^\s*\d+\.\s*', '', title or '')
    title_style = ParagraphStyle(
        'SectionTitle', fontName='Helvetica-Bold', fontSize=15, leading=20,
        textColor=SLATE_900,
    )
    chip = _icon_numbered_circle(number, size=26, fill=BRAND_600,
                                 text_color=WHITE, font_size=13)
    return Table(
        [[chip, Paragraph(clean_title, title_style)]],
        colWidths=[34, 6.6 * inch],
        style=TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (1, 0), (1, 0), 10),
        ]),
    )


def _numbered_steps(steps):
    """Render a numbered step list with a circular brand chip on each row.
    `steps` is a list of (label, desc) tuples.
    """
    step_style = ParagraphStyle(
        'NumberedStep', fontName='Helvetica', fontSize=10.5, leading=15,
        textColor=SLATE_700,
    )
    rows = []
    for i, (label, desc) in enumerate(steps, start=1):
        rows.append([
            _icon_numbered_circle(i, size=22, fill=BRAND_100,
                                  text_color=BRAND_700, font_size=10),
            Paragraph(f'<b>{label}.</b> {desc}', step_style),
        ])
    return Table(
        rows,
        colWidths=[30, 6.5 * inch],
        style=TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('LEFTPADDING', (1, 0), (1, -1), 8),
        ]),
    )


def _callout(styles, label, text):
    """Accent-50 callout with a glyph chip on the left.

    v3.43: the chip is colored according to the callout's *kind* (idea,
    warning, help, tip). The kind is auto-detected from the leading
    uppercase keywords in `label` via `_resolve_callout_icon`, so the
    curated content dict doesn't need an explicit kind field.
    """
    glyph, fill, text_color = _resolve_callout_icon(label)
    chip = _icon_rounded_square_glyph(glyph, size=22, fill=fill,
                                      text_color=text_color, font_size=13)

    label_p = Paragraph(label, styles['CalloutLabel'])
    body_p = Paragraph(text, styles['CalloutBody'])

    inner_grid = Table(
        [[chip, label_p],
         ['', body_p]],
        colWidths=[28, 6.2 * inch],
        style=TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('TOPPADDING', (0, 0), (-1, -1), 0),
            ('BOTTOMPADDING', (0, 0), (0, 0), 6),
            ('LEFTPADDING', (1, 0), (1, -1), 8),
        ]),
    )

    return Table(
        [[inner_grid]],
        colWidths=[6.9 * inch],
        style=TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), ACCENT_50),
            ('LINEBEFORE', (0, 0), (0, 0), 4, ACCENT_500),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('LEFTPADDING', (0, 0), (-1, -1), 14),
            ('RIGHTPADDING', (0, 0), (-1, -1), 14),
        ]),
    )


def _quick_reference_card(items):
    """v3.43: "Resumen visual" recap card placed at the end of all sections.

    `items` is a list of strings (key takeaways). Each item is rendered with
    a drawn brand dot on the left so the card reads as a quick-glance
    cheat-sheet rather than another text block.
    """
    label_style = ParagraphStyle(
        'RefLabel', fontName='Helvetica-Bold', fontSize=9, leading=12,
        textColor=BRAND_700, spaceAfter=2,
    )
    item_style = ParagraphStyle(
        'RefItem', fontName='Helvetica', fontSize=10.5, leading=15,
        textColor=SLATE_700,
    )

    def _dot():
        d = Drawing(12, 12)
        d.add(Circle(6, 6, 3, fillColor=ACCENT_500, strokeColor=None))
        return d

    rows = [[_dot(), Paragraph(text, item_style)] for text in items]
    grid = Table(
        rows,
        colWidths=[18, 6.0 * inch],
        style=TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
            ('LEFTPADDING', (1, 0), (1, -1), 6),
        ]),
    )

    return Table(
        [[Paragraph('RESUMEN VISUAL', label_style)], [grid]],
        colWidths=[6.9 * inch],
        style=TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), SLATE_50),
            ('BOX', (0, 0), (-1, -1), 1, SLATE_200),
            ('LINEBEFORE', (0, 0), (0, 0), 4, ACCENT_500),
            ('TOPPADDING', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('LEFTPADDING', (0, 0), (-1, -1), 18),
            ('RIGHTPADDING', (0, 0), (-1, -1), 14),
        ]),
    )


def _assistant_cards(styles, cards):
    """3-column row of assistant cards (ChatGPT / Claude / Gemini)."""
    cells = []
    for c in cards:
        cells.append([
            Paragraph(c['name'], styles['CardName']),
            Paragraph(c['maker'], styles['CardMaker']),
            Paragraph(c['desc'], styles['CardDesc']),
        ])
    table = Table(
        [cells],
        colWidths=[2.3 * inch] * 3,
        style=TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), WHITE),
            ('BOX', (0, 0), (0, 0), 1.5, BRAND_200),
            ('BOX', (1, 0), (1, 0), 1.5, ACCENT_500),
            ('BOX', (2, 0), (2, 0), 1.5, BRAND_600),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('LEFTPADDING', (0, 0), (-1, -1), 12),
            ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ]),
    )
    return table


def _three_steps_band(styles, steps):
    """Dark slate-900 band: 'Tres pasos para construir con IA' from index.html."""
    eyebrow = Paragraph(
        '<font color="#bfdbfe"><b>TRES PASOS PARA CONSTRUIR CON IA</b></font>',
        ParagraphStyle(
            'StepsEyebrow', fontName='Helvetica-Bold', fontSize=9,
            leading=12, textColor=BRAND_100, alignment=TA_CENTER,
            spaceAfter=10,
        ),
    )

    cells = []
    for i, (title, body) in enumerate(steps, start=1):
        cells.append([
            Paragraph(str(i), styles['StepNumber']),
            Paragraph(title, ParagraphStyle(
                'StepTitleWhite', fontName='Helvetica-Bold', fontSize=11,
                leading=14, textColor=WHITE, alignment=TA_CENTER, spaceAfter=2,
            )),
            Paragraph(body, ParagraphStyle(
                'StepBodyWhite', fontName='Helvetica', fontSize=9,
                leading=12, textColor=BRAND_100, alignment=TA_CENTER,
            )),
        ])
    steps_grid = Table(
        [cells],
        colWidths=[2.3 * inch] * 3,
        style=TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ]),
    )
    return Table(
        [[eyebrow], [steps_grid]],
        colWidths=[6.9 * inch],
        style=TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), SLATE_900),
            ('TOPPADDING', (0, 0), (-1, -1), 16),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 16),
            ('LEFTPADDING', (0, 0), (-1, -1), 14),
            ('RIGHTPADDING', (0, 0), (-1, -1), 14),
        ]),
    )


def _cta_band(styles, next_step, eyebrow='TU PRÓXIMO PASO',
              link_text='yocode.mx/curso/dashboard/  ·  Asistente de IA disponible 24/7'):
    """Final accent-orange-to-red gradient feel CTA band (flat color since
    ReportLab can't do CSS gradients) inviting the reader to the next step.

    v3.51: `eyebrow` and `link_text` are now optional parameters so other
    PDF generators (proposal_pdf.py, future invoice PDFs) can reuse this
    exact band without duplicating the styling. The lesson PDF keeps its
    original defaults so its callers are unaffected.
    """
    inner = [
        Paragraph(
            f'<font color="white"><b>{eyebrow}</b></font>',
            ParagraphStyle(
                'CtaEyebrow', fontName='Helvetica-Bold', fontSize=9,
                leading=12, textColor=WHITE, spaceAfter=6,
            ),
        ),
        Paragraph(
            f'<font color="white">{next_step}</font>',
            ParagraphStyle(
                'CtaBody', fontName='Helvetica', fontSize=11,
                leading=16, textColor=WHITE, spaceAfter=8,
            ),
        ),
        Paragraph(
            f'<font color="#fff7ed">{link_text}</font>',
            ParagraphStyle(
                'CtaLink', fontName='Helvetica-Bold', fontSize=10,
                leading=13, textColor=ACCENT_50,
            ),
        ),
    ]
    return Table(
        [[inner]],
        colWidths=[6.9 * inch],
        style=TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), ACCENT_500),
            ('TOPPADDING', (0, 0), (-1, -1), 18),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 18),
            ('LEFTPADDING', (0, 0), (-1, -1), 20),
            ('RIGHTPADDING', (0, 0), (-1, -1), 20),
        ]),
    )


def is_lesson_guide_available(lesson) -> bool:
    """Return True if `lesson` has a curated PDF guide.

    Used by both the view (to gate 404) and the template (to hide the
    download button on lessons without a guide yet).
    """
    return lesson is not None and lesson.number in _LESSON_GUIDE_CONTENT


def render_lesson_guide_pdf(lesson) -> bytes:
    """Render a lesson guide PDF for `lesson` and return the bytes.

    Raises KeyError if the lesson does not have a curated guide. Callers
    should pre-check with `is_lesson_guide_available()`.
    """
    content = _LESSON_GUIDE_CONTENT[lesson.number]
    styles = _build_styles()

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=letter,
        leftMargin=0.75 * inch, rightMargin=0.75 * inch,
        topMargin=0.95 * inch, bottomMargin=0.65 * inch,
        title=f"Equinox Finance · {content['title']}",
        author='Equinox Finance',
    )

    story = []

    # Eyebrow + title + subtitle
    story.append(Paragraph(content['eyebrow'].upper(), styles['Eyebrow']))
    story.append(Paragraph(content['title'], styles['H1']))
    story.append(Paragraph(content['subtitle'], styles['Subtitle']))

    # Meta row
    story.append(_meta_pill_row(styles, content['duration_min'], content['level']))
    story.append(Spacer(1, 16))

    # Objectives card
    story.append(_objectives_card(styles, content['objectives']))
    story.append(Spacer(1, 18))

    # Sections
    # v3.43: each section now opens with a numbered brand chip + a thin
    # divider between consecutive sections so the eye has a clear visual
    # anchor at every break. Numbered lists render with step badges instead
    # of inline "1.", and callouts get a glyph chip per kind.
    total_sections = len(content['sections'])
    for idx, section in enumerate(content['sections'], start=1):
        if idx > 1:
            story.append(Spacer(1, 12))
            story.append(_HRule(width=6.9 * inch))
            story.append(Spacer(1, 12))

        story.append(_section_header(idx, section['h']))
        if 'body' in section:
            story.append(Paragraph(section['body'], styles['Body']))

        # Optional sub-elements per section
        if 'cards' in section:
            story.append(Spacer(1, 6))
            story.append(_assistant_cards(styles, section['cards']))
            story.append(Spacer(1, 6))

        if 'numbered' in section:
            story.append(Spacer(1, 4))
            story.append(_numbered_steps(section['numbered']))
            story.append(Spacer(1, 4))

        if 'bullets' in section:
            for bullet in section['bullets']:
                story.append(Paragraph(f'•&nbsp;&nbsp;{bullet}',
                                       styles['Bullet']))
            story.append(Spacer(1, 4))

        if 'callout' in section:
            story.append(Spacer(1, 6))
            story.append(_callout(
                styles,
                section['callout']['label'],
                section['callout']['text'],
            ))

    # v3.43: "Resumen visual" recap card right before the three-steps band.
    # Renders only when the curated content includes a `quick_reference`
    # key; older entries without it skip this block.
    if content.get('quick_reference'):
        story.append(Spacer(1, 20))
        story.append(_quick_reference_card(content['quick_reference']))

    # Three-steps band (slate-900) recaps the platform's core promise
    story.append(Spacer(1, 22))
    story.append(_three_steps_band(styles, content['three_steps']))

    # Final CTA band (accent-orange)
    story.append(Spacer(1, 14))
    story.append(_cta_band(styles, content['next_step']))

    doc.build(
        story,
        onFirstPage=_draw_header_footer,
        onLaterPages=_draw_header_footer,
    )
    return buf.getvalue()
