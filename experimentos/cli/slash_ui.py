"""Selector slash independiente de modelos. prompt_toolkit opcional y sin historial en disco."""
from __future__ import annotations
import sys

MODE_DESCRIPTIONS = {
    "conversar": "Voz local y contexto conversacional",
    "consultar": "Recuperar fragmentos FTS5 sin invocar SLM",
    "extraer": "JSON con citas candidatas; no certifica contenido",
    "poema": "Explorar y componer texto creativo",
    "explorar": "Vecinos por coocurrencia y recuperación",
    "herramientas": "Llamadas locales tipadas y resultado exacto",
    "automatico": "Seleccionar ruta mediante reglas explícitas",
    "laboratorio": "Comparar modelos sucesivamente",
}
COMMANDS = {
    "/modo": "Elegir modo  ·  F2",
    "/modelos": "Seleccionar GGUF",
    "/ram": "Guardián y cierre por lotes",
    "/config": "Parámetros de inferencia",
    "/perfil": "Identidad neutra, Hija o personalizada",
    "/politica": "Modelo manual o recomendado",
    "/corpus": "Cargar archivos de texto",
    "/comparar": "Comparar modelos, misma consulta",
    **{"/"+k:v for k,v in MODE_DESCRIPTIONS.items()},
    "/buscar": "Recuperación FTS5 directa",
    "/calcular": "Cálculo exacto sin modelo",
    "/liberar": "Descargar modelo sin salir",
    "/estado": "Ver configuración activa",
    "/color": "Elegir paleta",
    "/registro": "Activar o desactivar registro local",
    "/reset": "Limpiar contexto de charla, no corpus",
    "/ayuda": "Guía de comandos",
    "/salir": "Cerrar la sesión y liberar modelo",
}
OPTIONS = {
    "/modo": MODE_DESCRIPTIONS,
    "/perfil": {"neutro":"Sin identidad inyectada", "hija":"Identidad de La Hija", "personalizado":"System de archivo"},
    "/politica": {"manual":"Control explícito del modelo","auto":"Roles del catálogo local"},
    "/color": {"acid":"Verde ácido","ambar":"Ámbar","cian":"Cian","rojo":"Rojo","morado":"Morado + verde ácido","mono":"Sin colores"},
}
ALIASES = {"chat":"conversar","auto":"automatico","lab":"laboratorio","tools":"herramientas","help":"ayuda","exit":"salir"}

def option_map(head,extras=None):
    return (extras or {}).get(head.casefold(),OPTIONS.get(head.casefold(),{}))

def suggestions(text,extras=None):
    """Tuplas (texto de sustitución, posición relativa, descripción), sin acciones."""
    if not text.startswith("/") or text.startswith("//") or "\n" in text:return []
    head,sep,tail=text.partition(" ")
    if not sep:
        key=head.casefold()
        return [(k,-len(head),v) for k,v in COMMANDS.items() if k.startswith(key)]
    opts=option_map(head,extras)
    if not opts or " " in tail:return []
    return [(k,-len(tail),v) for k,v in opts.items() if k.startswith(tail.casefold())]

def resolve_enter(text,extras=None):
    """Return (action, full line). Complete unique prefixes even before async suggestions arrive.
    menu: don't submit; edit: keep the line and let the value be typed; submit: run only this full line.
    """
    if not text.startswith("/") or text.startswith("//") or "\n" in text:
        return "submit",text
    head,sep,tail=text.partition(" ")
    head_lower=head.casefold()
    if not sep:
        if head_lower in COMMANDS:
            if option_map(head_lower,extras):
                return "menu",head_lower+" "
            return "submit",head_lower
        # Resolve explicit aliases without presenting them as another choice.
        if head_lower[1:] in ALIASES:return "submit","/"+ALIASES[head_lower[1:]]
        hits=suggestions(text,extras)
        if len(hits)==1:
            full=hits[0][0]
            return ("menu",full+" ") if option_map(full,extras) else ("submit",full)
        if hits:return "menu",text
        return "submit",text
    opts=option_map(head_lower,extras)
    if not opts:return "submit",text
    if " " in tail:return "submit",text
    if head_lower=="/config" and "=" in tail:
        return ("edit",head_lower+" "+tail) if not tail.split("=",1)[1] else ("submit",head_lower+" "+tail)
    if tail.casefold() in opts:
        if head_lower=="/config":return "edit",head_lower+" "+tail
        return "submit",head_lower+" "+tail.casefold()
    hits=suggestions(text,extras)
    if len(hits)==1:
        full=head_lower+" "+hits[0][0]
        return ("edit",full) if head_lower=="/config" else ("submit",full)
    if hits:return "menu",text
    return "submit",text

def parse_line(text):
    """(tipo, comando/modo, argumento). Compatibilidad ':' y escape '//'."""
    if text.startswith("//"):return ("text",None,text[1:])
    if text=="/":return ("command",":slash-help","")
    if text.startswith("/"):
        cmd,_,arg=text[1:].partition(" ")
        cmd=ALIASES.get(cmd.casefold(),cmd.casefold())
        if cmd in MODE_DESCRIPTIONS:return ("mode",cmd,arg.strip())
        return ("command",":"+cmd,arg.strip())
    if text.startswith(":"):
        cmd,_,arg=text.partition(" ")
        return ("command",cmd.casefold(),arg.strip())
    return ("text",None,text)

def command_guide():
    return "\n".join(f"{name:16} {desc}" for name,desc in COMMANDS.items())

class SlashInput:
    def __init__(self,enabled=True,session_factory=None,options_provider=None):
        self.session=None
        self.active=False
        self.options_provider=options_provider or (lambda:{})
        if not enabled or (session_factory is None and not (sys.stdin.isatty() and sys.stdout.isatty())):return
        try:
            from prompt_toolkit import PromptSession
            from prompt_toolkit.completion import Completer, Completion
            from prompt_toolkit.key_binding import KeyBindings
            from prompt_toolkit.filters import has_completions
            from prompt_toolkit.shortcuts import CompleteStyle
            from prompt_toolkit.history import InMemoryHistory
        except ImportError:return
        options_provider=self.options_provider
        class SlashCompleter(Completer):
            def get_completions(self,document,complete_event):
                if document.cursor_position!=len(document.text):return
                for value,pos,desc in suggestions(document.text_before_cursor,options_provider()):
                    yield Completion(value,start_position=pos,display=value,display_meta=desc)
        kb=KeyBindings()
        @kb.add("f2")
        def mode_picker(event):
            b=event.current_buffer
            # Do not discard an unsent line; F2 on an empty prompt only.
            if b.text:
                event.app.output.bell()
                return
            b.text="/modo ";b.cursor_position=len(b.text);b.start_completion(select_first=False)
        @kb.add("escape",filter=has_completions,eager=True)
        def hide_menu(event):
            event.current_buffer.cancel_completion()
        @kb.add("enter",eager=True)
        def accept_selected(event):
            b=event.current_buffer
            state=b.complete_state
            if state and state.current_completion:
                b.apply_completion(state.current_completion)
            elif state:
                b.cancel_completion()
            action,value=resolve_enter(b.text,options_provider())
            if b.text!=value:
                b.text=value;b.cursor_position=len(value)
            if action=="menu":
                b.start_completion(select_first=False)
                return
            if action=="edit":
                return
            b.validate_and_handle()
        factory=session_factory or PromptSession
        try:
            self.session=factory(completer=SlashCompleter(),complete_while_typing=True,
                complete_style=CompleteStyle.COLUMN,reserve_space_for_menu=6,
                key_bindings=kb,history=InMemoryHistory(),enable_history_search=False)
            self.active=True
        except (OSError,ValueError):
            # A noninteractive executor or unsupported terminal can safely use input.
            self.session=None
    def read(self,label,theme="acid",toolbar=None):
        if not self.active:
            value=input(label)
            # Basic terminals still support unambiguous prefix resolution, without automatic submenu invocation.
            action,full=resolve_enter(value,self.options_provider())
            return full if action=="submit" else value
        from prompt_toolkit.styles import Style
        from prompt_toolkit.formatted_text import FormattedText
        colors={"acid":"#8fe35b","ambar":"#e7b55c","cian":"#66dcdb","rojo":"#ff716b","morado":"#bd83ff","mono":""}
        color=colors.get(theme,"")
        style=Style.from_dict({"prompt":(color+" bold").strip(),
            "completion-menu.completion.current":("reverse "+color).strip(),
            "completion-menu.meta.completion.current":("reverse "+color).strip(),
            "bottom-toolbar":("reverse "+color).strip()})
        # Prompt text and status passed as literal, not HTML.
        return self.session.prompt(FormattedText([("class:prompt",label)]),style=style,
            bottom_toolbar=(lambda:toolbar()) if toolbar else None)
