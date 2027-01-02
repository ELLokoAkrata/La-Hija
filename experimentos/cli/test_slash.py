import unittest
from unittest.mock import patch
import slash_ui as S
class SlashTests(unittest.TestCase):
    def test_slash_lists_all(self):
        r=S.suggestions("/")
        self.assertEqual(len(r),len(S.COMMANDS))
        self.assertTrue(all(x[1]==-1 for x in r))
        self.assertIn("/ram",[x[0] for x in r])
    def test_prefix_and_case(self):
        self.assertEqual([x[0] for x in S.suggestions("/RA")],["/ram"])
        self.assertFalse(S.suggestions("/qz"))
        self.assertFalse(S.suggestions("poema /"))
    def test_modes_and_meta(self):
        modes=S.suggestions("/modo ")
        self.assertEqual([x[0] for x in modes],list(S.MODE_DESCRIPTIONS))
        self.assertEqual(S.suggestions("/modo po")[0][0:2],("poema",-2))
        self.assertEqual(S.suggestions("/perfil h")[0][0],"hija")
        self.assertFalse(S.suggestions("/poema un texto"))
    def test_parse_mode_and_prompt(self):
        self.assertEqual(S.parse_line("/poema"),("mode","poema",""))
        self.assertEqual(S.parse_line("/poema sobre fuego"),("mode","poema","sobre fuego"))
        self.assertEqual(S.parse_line("/auto"),("mode","automatico",""))
        self.assertEqual(S.parse_line("/modo herramientas"),("command",":modo","herramientas"))
    def test_compatibility(self):
        self.assertEqual(S.parse_line(":poema algo"),("command",":poema","algo"))
        self.assertEqual(S.parse_line("/ram"),("command",":ram",""))
        self.assertEqual(S.parse_line("/"),("command",":slash-help",""))
        self.assertEqual(S.parse_line("Hola / adios"),("text",None,"Hola / adios"))
        self.assertEqual(S.parse_line("//ruta"),("text",None,"/ruta"))
    def test_simple_mode(self):
        with patch("builtins.input",return_value="/ram") as inp:
            self.assertFalse(S.SlashInput(enabled=False).active)
            self.assertEqual(S.SlashInput(enabled=False).read("test"),"/ram")
            inp.assert_called_once()
    def test_live_completer_api(self):
        try:
            from prompt_toolkit import PromptSession
            from prompt_toolkit.document import Document
            from prompt_toolkit.completion import CompleteEvent
            from prompt_toolkit.input import create_pipe_input
            from prompt_toolkit.output import DummyOutput
        except ImportError:self.skipTest("prompt_toolkit opcional")
        with create_pipe_input() as pipe:
            ui=S.SlashInput(session_factory=lambda **kw:PromptSession(input=pipe,output=DummyOutput(),**kw))
            self.assertTrue(ui.active)
            found=list(ui.session.completer.get_completions(Document("/mo"),CompleteEvent(completion_requested=True)))
            self.assertEqual([x.text for x in found],["/modo","/modelos"])
            self.assertTrue(all(x.start_position==-3 for x in found))
            pipe.send_text("/modo poema\r")
            self.assertEqual(ui.read("lab > ","mono"),"/modo poema")
    def test_interactive_tab_completion_without_actions(self):
        try:
            from prompt_toolkit import PromptSession
            from prompt_toolkit.input import create_pipe_input
            from prompt_toolkit.output import DummyOutput
        except ImportError:self.skipTest("prompt_toolkit opcional")
        import threading,time
        with create_pipe_input() as pipe:
            ui=S.SlashInput(session_factory=lambda **kw:PromptSession(input=pipe,output=DummyOutput(),**kw))
            def feed():
                time.sleep(.1);pipe.send_text("/ra");time.sleep(.3);pipe.send_text("\t");time.sleep(.3);pipe.send_text("\r")
            w=threading.Thread(target=feed,daemon=True);w.start()
            self.assertEqual(ui.read("lab > ","mono"),"/ram");w.join(2)


class EnterTests(unittest.TestCase):
    def test_unique_without_async_completion(self):
        self.assertEqual(S.resolve_enter("/ra"),("submit","/ram"))
        self.assertEqual(S.resolve_enter("/poe"),("submit","/poema"))
        self.assertEqual(S.resolve_enter("/RA"),("submit","/ram"))
    def test_ambiguous_not_submitted(self):
        self.assertEqual(S.resolve_enter("/mo"),("menu","/mo"))
        self.assertEqual(S.resolve_enter("/"),("menu","/"))
    def test_submenu(self):
        self.assertEqual(S.resolve_enter("/modo"),("menu","/modo "))
        self.assertEqual(S.resolve_enter("/perf"),("menu","/perfil "))
        self.assertEqual(S.resolve_enter("/modo po"),("submit","/modo poema"))
        self.assertEqual(S.resolve_enter("/color mor"),("submit","/color morado"))
        self.assertEqual(S.resolve_enter("/perfil h"),("submit","/perfil hija"))
    def test_dynamic_models_and_config(self):
        extra={"/modelos":{"1":"A","2":"C2a"},"/config":{"temperature=":"Actual .3","context=":"Actual 1024"}}
        self.assertEqual(S.resolve_enter("/modelos",extra),("menu","/modelos "))
        self.assertEqual(S.resolve_enter("/modelos 2",extra),("submit","/modelos 2"))
        self.assertEqual(S.resolve_enter("/config tem",extra),("edit","/config temperature="))
        self.assertEqual(S.resolve_enter("/config temperature=",extra),("edit","/config temperature="))
        self.assertEqual(S.resolve_enter("/config temperature=0.7",extra),("submit","/config temperature=0.7"))
    def test_free_text_unchanged(self):
        self.assertEqual(S.resolve_enter("/poema fuego y memoria"),("submit","/poema fuego y memoria"))
        self.assertEqual(S.resolve_enter("hola"),("submit","hola"))
        self.assertEqual(S.resolve_enter("//ruta"),("submit","//ruta"))
    def test_actual_enter_prefix(self):
        from prompt_toolkit import PromptSession
        from prompt_toolkit.input import create_pipe_input
        from prompt_toolkit.output import DummyOutput
        with create_pipe_input() as pipe:
            ui=S.SlashInput(session_factory=lambda **kw:PromptSession(input=pipe,output=DummyOutput(),**kw))
            pipe.send_text("/ra\r")
            self.assertEqual(ui.read("lab > ","morado"),"/ram")
    def test_actual_enter_submenu(self):
        from prompt_toolkit import PromptSession
        from prompt_toolkit.input import create_pipe_input
        from prompt_toolkit.output import DummyOutput
        import threading,time
        with create_pipe_input() as pipe:
            ui=S.SlashInput(session_factory=lambda **kw:PromptSession(input=pipe,output=DummyOutput(),**kw))
            def feed():
                time.sleep(.1);pipe.send_text("/modo\r");time.sleep(.4);pipe.send_text("po\r")
            w=threading.Thread(target=feed,daemon=True);w.start()
            self.assertEqual(ui.read("lab > ","morado"),"/modo poema");w.join(2)

if __name__=="__main__":unittest.main(verbosity=2)
