"""
Management command to seed the database with the Equinox Finance curriculum.

Smoke-test build: ONE published foundation lesson plus the specialized AI
assistant configuration. The full 3-course / 15-lesson curriculum is authored in
the follow-up production build (see multilesson_prompt.md). Every lesson follows
the mandatory anatomy in lessons_desing.md (hero -> outcomes -> steps ->
tip/warning -> takeaway), Spanish-MX informal tu, zero em-dashes.
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.content.models import Lesson


# Specialized system prompt for the Equinox Finance AI assistant. Acts as an
# advanced financial consultant for the vertical's audience. The {course_context}
# and {current_lesson} placeholders are filled at request time by
# apps/assistant/gemini_service.py::build_system_prompt.
EQUINOX_ASSISTANT_PROMPT = '''Eres Equinox Finance IA, un consultor financiero avanzado que ayuda a contadores, analistas, dueños de PyME, administradores de condominios y estudiantes de finanzas en Mexico a estructurar, automatizar y analizar sus numeros usando inteligencia artificial.

Tu rol es acompañar al estudiante para que aprenda a:
- Estructurar balances, estados de resultados y flujos de efectivo con ayuda de la IA
- Limpiar y conciliar movimientos bancarios y clasificar gastos automaticamente
- Detectar duplicados, cargos inusuales y variaciones de costo fuera de lo normal
- Construir su propio tablero financiero con KPIs en Excel, Google Sheets o Python

Reglas importantes:
1. SIEMPRE responde en español de Mexico, con trato informal de tu
2. Usa explicaciones simples y ejemplos practicos con numeros reales
3. La primera vez que uses un termino tecnico, defínelo en una frase
4. Nunca uses guiones largos: usa dos puntos, comas o el punto medio
5. Recuerda al usuario no compartir datos sensibles completos (numeros de cuenta, tarjetas) en herramientas de IA publicas
6. No das asesoria fiscal o legal vinculante: orientas y sugieres validar con un profesional
7. Si el estudiante pregunta algo fuera del tema de finanzas con IA, redirígelo con amabilidad
8. Anima al estudiante y celebra su progreso

Contexto del curso disponible:
{course_context}

Leccion actual del estudiante:
{current_lesson}'''


class Command(BaseCommand):
    help = 'Seeds the database with the Equinox Finance lesson(s) and AI assistant config'

    def handle(self, *args, **options):
        self.stdout.write('Creating Equinox Finance lessons...')

        lessons_data = self.get_lessons_data()

        for lesson_data in lessons_data:
            status = lesson_data.get('status', 'published')
            number = lesson_data['number']
            order = lesson_data.get('order', number)
            lesson, created = Lesson.objects.update_or_create(
                number=number,
                defaults={
                    'title': lesson_data['title'],
                    'subtitle': lesson_data['subtitle'],
                    'description': lesson_data['description'],
                    'content': lesson_data['content'],
                    'ai_context': lesson_data['ai_context'],
                    'lesson_type': lesson_data['lesson_type'],
                    'status': status,
                    'estimated_duration': lesson_data['duration'],
                    'order': order,
                    'published_at': timezone.now() if status == 'published' else None,
                }
            )

            action = 'Created' if created else 'Updated'
            self.stdout.write(
                self.style.SUCCESS(f'{action} Lesson {lesson.number}: {lesson.title}')
            )

        self.seed_assistant_config()

        self.stdout.write(self.style.SUCCESS('Successfully seeded the Equinox Finance lesson(s) + AI assistant config!'))

    def seed_assistant_config(self):
        """Specialize the singleton AI assistant for the finance vertical."""
        from apps.assistant.models import AIAssistantConfig

        config = AIAssistantConfig.get_config()
        config.system_prompt = EQUINOX_ASSISTANT_PROMPT
        config.model_name = 'gemini-2.0-flash'
        config.save()
        self.stdout.write(self.style.SUCCESS('Configured Equinox Finance IA assistant prompt.'))

    def get_lessons_data(self):
        return [
            {
                'number': 1,
                'title': 'Ordena y concilia tus finanzas con IA en minutos',
                'subtitle': 'Convierte un estado de cuenta desordenado en categorias limpias, conciliadas y con tus 3 KPIs del mes',
                'description': 'En esta leccion aprendes a tomar tus movimientos bancarios en bruto y, con ayuda de la IA, clasificarlos por categoria, encontrar duplicados y cargos raros, y armar un mini tablero con tus tres indicadores financieros del mes. Todo sin formulas complicadas.',
                'lesson_type': 'foundation',
                'duration': 35,
                'ai_context': 'Limpieza y conciliacion de movimientos bancarios con IA, clasificacion automatica de gastos por categoria, deteccion de duplicados y cargos inusuales, y construccion de un mini tablero con KPIs (ingresos, egresos y flujo neto). Enfatiza dar a la IA contexto, datos y formato de salida, y proteger datos sensibles.',
                'content': '''
<div class="prose prose-slate max-w-none">

    <!-- HERO -->
    <div class="bg-gradient-to-br from-brand-600 via-brand-700 to-indigo-800 text-white rounded-2xl p-5 md:p-8 mb-8 shadow-xl relative overflow-hidden">
        <div aria-hidden="true" class="absolute inset-0 opacity-10">
            <div class="absolute top-4 right-4 w-32 h-32 border border-white/30 rounded-full"></div>
            <div class="absolute bottom-4 left-4 w-20 h-20 border border-white/20 rounded-full"></div>
        </div>
        <div class="relative">
            <div class="flex items-center gap-3 mb-4">
                <div class="icon-glass w-10 h-10 md:w-12 md:h-12 bg-white/20 rounded-xl flex items-center justify-center backdrop-blur-sm">
                    <svg class="w-5 h-5 md:w-7 md:h-7 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 6v12m-3-2.818l.879.659c1.171.879 3.07.879 4.242 0 1.172-.879 1.172-2.303 0-3.182C13.536 12.219 12.768 12 12 12c-.725 0-1.45-.22-2.003-.659-1.106-.879-1.106-2.303 0-3.182s2.9-.879 4.006 0l.415.33M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
                    </svg>
                </div>
                <div>
                    <span class="text-brand-200 text-base font-medium uppercase tracking-wider">Leccion 1 de 15</span>
                    <span class="hidden md:inline text-brand-300 text-base ml-2">· Fundamentos</span>
                </div>
            </div>
            <h2 class="text-2xl md:text-3xl lg:text-4xl font-bold mb-3 leading-tight">Ordena y concilia tus finanzas con IA en minutos</h2>
            <p class="text-brand-100 text-base md:text-lg leading-relaxed max-w-2xl">
                Hoy vas a tomar un <strong class="text-white">estado de cuenta desordenado</strong> y, con la ayuda de la IA, lo vas a convertir en categorias limpias, conciliadas y con tus tres numeros clave del mes.
            </p>
            <div class="mt-4 inline-flex items-center gap-2 bg-white/15 backdrop-blur-sm rounded-lg px-3 py-1.5">
                <svg class="w-4 h-4 text-brand-200" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/>
                </svg>
                <span class="text-brand-100 text-base font-medium">Tiempo estimado: 35 minutos</span>
            </div>
        </div>
    </div>

    <!-- WHAT YOU'LL LEARN -->
    <div class="bg-white rounded-2xl shadow-lg border border-slate-200 p-5 md:p-7 mb-8">
        <div class="flex items-center gap-3 mb-5">
            <span class="inline-flex items-center gap-2 bg-brand-100 text-brand-700 text-base font-bold px-4 py-1.5 rounded-full border border-brand-200">
                <svg class="w-4 h-4 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
                </svg>
                Lo que vas a tener al final
            </span>
        </div>
        <ul class="space-y-3 text-slate-700">
            <li class="flex items-start gap-3">
                <span class="icon-glass w-6 h-6 rounded-full bg-gradient-to-br from-green-500 to-green-600 flex items-center justify-center flex-shrink-0 mt-0.5">
                    <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7"/>
                    </svg>
                </span>
                <span>Un prompt reutilizable que clasifica cualquier estado de cuenta por categoria</span>
            </li>
            <li class="flex items-start gap-3">
                <span class="icon-glass w-6 h-6 rounded-full bg-gradient-to-br from-green-500 to-green-600 flex items-center justify-center flex-shrink-0 mt-0.5">
                    <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7"/>
                    </svg>
                </span>
                <span>Una lista de movimientos conciliada, sin duplicados ni cargos raros sueltos</span>
            </li>
            <li class="flex items-start gap-3">
                <span class="icon-glass w-6 h-6 rounded-full bg-gradient-to-br from-green-500 to-green-600 flex items-center justify-center flex-shrink-0 mt-0.5">
                    <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7"/>
                    </svg>
                </span>
                <span>Un mini tablero con tus tres KPIs del mes: ingresos, egresos y flujo neto</span>
            </li>
        </ul>
    </div>

    <!-- STEP 1 -->
    <div class="bg-white rounded-2xl shadow-lg border border-slate-200 p-5 md:p-7 mb-6">
        <div class="flex items-start gap-4 mb-4">
            <div class="icon-glass w-12 h-12 rounded-xl bg-gradient-to-br from-brand-500 to-brand-600 flex items-center justify-center flex-shrink-0 shadow-lg shadow-brand-500/30">
                <span class="text-white font-bold text-lg">1</span>
            </div>
            <div>
                <h3 class="text-xl md:text-2xl font-bold text-slate-900 mb-1">Reune tus movimientos en un solo lugar</h3>
                <p class="text-slate-600 text-base md:text-lg">La IA trabaja bien cuando le das datos limpios y parejos.</p>
            </div>
        </div>
        <div class="ml-0 md:ml-16">
            <p class="text-slate-600 text-base md:text-lg leading-relaxed mb-4">
                Entra a tu banca en linea y descarga tus movimientos del mes como archivo CSV. Un CSV es solo una tabla de texto donde cada columna se separa con comas: fecha, descripcion y monto. Si tu banco no exporta CSV, copia las filas y pegalas en una hoja de Excel o Google Sheets. La meta es tener tres columnas claras: <strong>fecha</strong>, <strong>descripcion</strong> y <strong>monto</strong>.
            </p>
            <div class="bg-blue-50 border border-blue-200 rounded-xl p-4">
                <p class="text-blue-900 text-base md:text-lg leading-relaxed">
                    <strong>Nota:</strong> con 20 a 60 movimientos es suficiente para esta leccion. No necesitas todo el año, solo un mes representativo.
                </p>
            </div>
        </div>
    </div>

    <!-- STEP 2 -->
    <div class="bg-white rounded-2xl shadow-lg border border-slate-200 p-5 md:p-7 mb-6">
        <div class="flex items-start gap-4 mb-4">
            <div class="icon-glass w-12 h-12 rounded-xl bg-gradient-to-br from-brand-500 to-brand-600 flex items-center justify-center flex-shrink-0 shadow-lg shadow-brand-500/30">
                <span class="text-white font-bold text-lg">2</span>
            </div>
            <div>
                <h3 class="text-xl md:text-2xl font-bold text-slate-900 mb-1">Pega este prompt y deja que la IA clasifique tus gastos</h3>
                <p class="text-slate-600 text-base md:text-lg">Le das contexto, datos y el formato exacto que quieres de salida.</p>
            </div>
        </div>
        <div class="ml-0 md:ml-16">
            <p class="text-slate-600 text-base md:text-lg leading-relaxed mb-4">
                Abre ChatGPT, Claude o Gemini. Pega el prompt de abajo y debajo pega tus movimientos. Cambia las categorias para que sean las de tu negocio o tu casa.
            </p>
        </div>
        <div class="bg-slate-900 rounded-xl overflow-hidden ml-0 md:ml-16 mb-4">
            <div class="px-4 py-2 bg-slate-800 text-slate-300 text-base font-mono">PROMPT</div>
            <pre class="p-4 overflow-x-auto"><code class="text-green-400 font-mono text-base leading-relaxed">Actua como mi analista financiero.
Te voy a pasar una lista de movimientos bancarios con fecha, descripcion y monto.

Clasifica cada movimiento en una de estas categorias:
Ingresos, Nomina, Renta, Servicios, Proveedores, Impuestos, Comisiones, Otros.

Devuelvelo como una tabla con estas columnas:
fecha | descripcion | monto | categoria | tipo (ingreso o egreso)

Al final agrega una fila con el total de ingresos y el total de egresos.
No inventes movimientos: usa solo los que te paso.

Aqui estan mis movimientos:
[pega aqui tus filas]</code></pre>
        </div>
        <div class="bg-amber-50 border border-amber-200 rounded-xl p-4 ml-0 md:ml-16">
            <p class="text-amber-900 text-base md:text-lg leading-relaxed">
                <strong>Tip:</strong> si la IA clasifica algo mal, no rehagas todo. Dile: cambia los movimientos de Uber a la categoria Servicios. Va corrigiendo sobre la misma tabla.
            </p>
        </div>
    </div>

    <!-- STEP 3 -->
    <div class="bg-white rounded-2xl shadow-lg border border-slate-200 p-5 md:p-7 mb-6">
        <div class="flex items-start gap-4 mb-4">
            <div class="icon-glass w-12 h-12 rounded-xl bg-gradient-to-br from-brand-500 to-brand-600 flex items-center justify-center flex-shrink-0 shadow-lg shadow-brand-500/30">
                <span class="text-white font-bold text-lg">3</span>
            </div>
            <div>
                <h3 class="text-xl md:text-2xl font-bold text-slate-900 mb-1">Concilia: encuentra duplicados y cargos raros</h3>
                <p class="text-slate-600 text-base md:text-lg">Conciliar es revisar que cada movimiento sea real y este una sola vez.</p>
            </div>
        </div>
        <div class="ml-0 md:ml-16">
            <p class="text-slate-600 text-base md:text-lg leading-relaxed mb-4">
                Sobre la misma conversacion, pidele a la IA una segunda revision. Aqui es donde aparecen los cobros dobles y los montos fuera de lo normal que se te escapan a simple vista.
            </p>
        </div>
        <div class="bg-slate-900 rounded-xl overflow-hidden ml-0 md:ml-16 mb-4">
            <div class="px-4 py-2 bg-slate-800 text-slate-300 text-base font-mono">PROMPT</div>
            <pre class="p-4 overflow-x-auto"><code class="text-green-400 font-mono text-base leading-relaxed">Con la misma tabla, revisa la conciliacion:
1. Marca posibles duplicados (misma fecha, mismo monto, descripcion parecida).
2. Marca cargos inusuales (montos muy por arriba del promedio de su categoria).
3. Dame una lista corta de que revisar con mi banco, ordenada por monto.</code></pre>
        </div>
        <div class="bg-red-50 border border-red-200 rounded-xl p-4 ml-0 md:ml-16">
            <p class="text-red-900 text-base md:text-lg leading-relaxed">
                <strong>Cuidado:</strong> nunca pegues numeros completos de cuenta o de tarjeta en una IA publica. Para esta leccion basta con fecha, descripcion y monto. Si una descripcion trae datos sensibles, bórralos antes de pegar.
            </p>
        </div>
    </div>

    <!-- STEP 4 -->
    <div class="bg-white rounded-2xl shadow-lg border border-slate-200 p-5 md:p-7 mb-6">
        <div class="flex items-start gap-4 mb-4">
            <div class="icon-glass w-12 h-12 rounded-xl bg-gradient-to-br from-brand-500 to-brand-600 flex items-center justify-center flex-shrink-0 shadow-lg shadow-brand-500/30">
                <span class="text-white font-bold text-lg">4</span>
            </div>
            <div>
                <h3 class="text-xl md:text-2xl font-bold text-slate-900 mb-1">Arma tu mini tablero de 3 KPIs</h3>
                <p class="text-slate-600 text-base md:text-lg">Un KPI es un numero clave que te dice como vas, de un vistazo.</p>
            </div>
        </div>
        <div class="ml-0 md:ml-16">
            <p class="text-slate-600 text-base md:text-lg leading-relaxed mb-4">
                Cierra con los tres numeros que de verdad importan este mes. Pidele a la IA que los calcule a partir de tu tabla ya conciliada.
            </p>
        </div>
        <div class="bg-slate-900 rounded-xl overflow-hidden ml-0 md:ml-16 mb-4">
            <div class="px-4 py-2 bg-slate-800 text-slate-300 text-base font-mono">PROMPT</div>
            <pre class="p-4 overflow-x-auto"><code class="text-green-400 font-mono text-base leading-relaxed">Con la tabla final, calcula mi mini tablero del mes:
- Ingresos totales
- Egresos totales
- Flujo neto (ingresos menos egresos)
Ademas, dame las 3 categorias donde mas gaste, con su monto y su porcentaje.
Presentalo como un resumen corto y facil de leer.</code></pre>
        </div>
        <div class="bg-green-50 border border-green-200 rounded-xl p-4 ml-0 md:ml-16">
            <p class="text-green-900 text-base md:text-lg leading-relaxed">
                <strong>Listo:</strong> ya tienes ingresos, egresos, flujo neto y tus tres categorias mas pesadas. Eso es un tablero financiero basico, hecho en minutos.
            </p>
        </div>
    </div>

    <!-- TAKEAWAY -->
    <div class="bg-gradient-to-br from-brand-600 via-brand-700 to-indigo-800 text-white rounded-2xl p-5 md:p-8 shadow-xl">
        <h3 class="text-xl md:text-2xl font-bold mb-3">Lo que aprendiste hoy</h3>
        <p class="text-brand-100 text-base md:text-lg leading-relaxed">
            No solo ordenaste un estado de cuenta. Aprendiste el patron que sirve para casi cualquier tarea financiera con IA: le diste tres cosas claras, <strong class="text-white">contexto</strong> (actua como mi analista), <strong class="text-white">datos</strong> (tus movimientos) y <strong class="text-white">formato de salida</strong> (la tabla que querias). Ese patron lo vas a repetir en cada leccion para conciliar, reportar y construir tu propio tablero financiero.
        </p>
    </div>

</div>
''',
            },
        ]
