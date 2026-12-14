"""Regressão do editor com pastas temporárias e uma ROM local do usuário."""
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Ferramentas'))
import projeto as p


class EditorTest(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.proj=p.Project(self.root)
        self.key=('falas','116962')

    def test_sem_rom(self):
        a=self.proj
        self.assertIsNone(a.rom)
        self.assertFalse(a.issues())
        self.assertEqual(p.norm('AÇÕES À NOITE'),'acoes a noite')
        self.assertTrue(all(r['origem']=='revisada' for r in a.catalog.values()))
        with self.assertRaises(ValueError):
            a.open_rom(p.BASE)
        with self.assertRaises(ValueError):
            a.generate()

    def test_referencia(self):
        a=self.proj
        a.open_rom(p.c.SOURCE)
        self.assertEqual(len(a.en),len(a.keys))
        self.assertIn('manager',a.en[self.key])
        self.assertEqual(a.verify(),p.c.BIN.read_bytes())
        self.assertIn('à',p.c.SLOTS)
        self.assertNotEqual(p.c.mensagem('à'),p.c.mensagem('a'))

    def test_edicoes(self):
        a=self.proj
        a.open_rom(p.c.SOURCE)
        a.save()
        old=a.file.read_bytes()
        t='<O gerente boceja.>\n\nBoa noite!\n\nO que deseja?'
        a.set(self.key,t)
        rom,patch=a.generate()
        self.assertEqual(rom.parent,self.root/'Edicoes')
        self.assertEqual((a.folder/'pt-BR.anterior.json').read_bytes(),old)
        self.assertNotEqual(rom.read_bytes(),p.c.BIN.read_bytes())
        self.assertEqual(patch.read_bytes(),p.c.patch(a.rom,rom.read_bytes()))
        self.assertEqual(hashlib.sha256(p.c.SOURCE.read_bytes()).hexdigest(),p.c.SHA)
        self.assertEqual(p.text(p.Project(self.root).tr,self.key),t)
        a.set(self.key,'<'+('A'*254)+'>')
        self.assertIn(p.title(self.key),a.issues())
        with self.assertRaises(ValueError):
            a.generate()

    def test_campos(self):
        a=self.proj
        a.open_rom(p.c.SOURCE)
        for key,t in [(self.key,'Sem marcadores'),(('inicio','titulo_1'),'Curto'),
                      (('pistas','0c52e3'),'Senha inválida'),
                      (('fixos','0f3da3'),'Preço $')]:
            a.set(key,t)
            self.assertTrue(a.problem(key))
        with self.assertRaises(ValueError):
            a.import_json(p.BASE)

    def test_interface_grafica(self):
        import editor
        sys.argv.append('--autoteste')
        self.addCleanup(sys.argv.pop)
        app=editor.Editor(self.root)
        self.addCleanup(app.destroy)
        app.p.open_rom(p.c.SOURCE)
        app.search.set('116962')
        app.update()
        self.assertEqual(app.key(),self.key)
        app.edit.replace('1.0','end-1c','<Olá, viajante!>\n\nComo vai?')
        app.update()
        self.assertTrue(app.save())
        app.revert(True)
        app.update()
        self.assertEqual(app.p.tr,app.p.base)
        app.revert(False)
        app.update()
        self.assertEqual(app.p.tr,app.p.saved)
        app.search.set('manager yawns')
        app.update()
        self.assertEqual(app.key(),self.key)


if __name__=='__main__':
    unittest.main(verbosity=2)
