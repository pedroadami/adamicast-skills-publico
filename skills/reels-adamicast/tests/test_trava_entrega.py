import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from finalize_with_closing import identidade_pendente

class TravaEntrega(unittest.TestCase):
    def status(self, framing):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/'src').mkdir()
            if framing is not None: (Path(d)/'src/framing.json').write_text(json.dumps(framing), encoding='utf-8')
            return identidade_pendente(d)

    def test_libera_cadastro_e_aprovacao_de_pedro(self):
        self.assertIsNone(self.status({'review': {'status': 'cadastro_voz_rosto'}}))
        self.assertIsNone(self.status({'review': {'status': 'aprovado_pedro'}}))

    def test_trava_pendente_texto_livre_e_ausente(self):
        self.assertEqual(self.status({'review': {'status': 'pending_audio_visual_review'}}), 'pending_audio_visual_review')
        self.assertEqual(self.status({'review': {'status': 'user_approved'}}), 'user_approved')  # texto livre do lote antigo nao vale
        self.assertEqual(self.status({'review': None}), 'sem status')
        self.assertEqual(self.status({}), 'sem status')

    def test_projeto_antigo_sem_framing_nao_trava(self):
        self.assertIsNone(self.status(None))

if __name__ == '__main__':
    unittest.main()
