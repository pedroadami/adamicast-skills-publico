import sys, unittest
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from framing_rules import crop_window, assign_voices, merge_short, match_voices

class FramingRegression(unittest.TestCase):
    def test_solo_face_centered_with_neighbor(self):
        box=(1300,100,180,200)
        crop=crop_window([box],[(500,120,200,220)],1080/1920,.24,600,True,width=1920,height=1080)
        x=(box[0]+box[2]/2-crop['x'])/crop['w']
        self.assertLessEqual(abs(x-.5), .05, (x,crop))
        self.assertLessEqual(crop['y'], box[1]-.5*box[3])
        self.assertGreaterEqual(crop['y']+crop['h'],box[1]+box[3]*1.35)

    def test_voice_fragments_can_belong_to_same_person(self):
        scores=np.array([[.95,.2],[.9,.1],[.1,.95]])
        self.assertEqual(assign_voices(scores,np.array([20,3,10])), {0:0,1:0,2:1})

    def test_tied_visible_pair_stays_unknown(self):
        self.assertEqual(assign_voices(np.array([[.9,.9]]), np.array([20])), {})

    def test_short_new_speaker_cannot_extend_previous_solo(self):
        plan=[[0,4,'solo0'],[4,5,'solo1'],[5,9,'solo0']]
        merged=merge_short(plan,1.5)
        self.assertFalse(any(s<=4.5<e and label=='solo0' for s,e,label in merged),merged)

    def test_short_opening_cannot_show_next_speaker_solo(self):
        merged=merge_short([[0,1,'solo0'],[1,5,'solo1']],1.5)
        self.assertFalse(any(s<=.5<e and label=='solo1' for s,e,label in merged),merged)

    def test_interjection_keeps_long_solo(self):
        merged=merge_short([[0,30,'solo0'],[30,31,'stack'],[31,60,'solo0']],1.5)
        self.assertEqual(merged,[[0,29.5,'solo0'],[29.5,31,'stack'],[31,60,'solo0']])

    def test_short_opening_keeps_next_long_solo(self):
        merged=merge_short([[0,1,'stack'],[1,45,'solo1']],1.5)
        self.assertEqual(merged,[[0,1.5,'stack'],[1.5,45,'solo1']])

    def test_run_of_short_turns_is_one_stack(self):
        merged=merge_short([[0,10,'solo0'],[10,11,'solo1'],[11,12,'solo0'],[12,13,'solo1'],[13,23,'solo0']],1.5)
        self.assertEqual(merged,[[0,9.5,'solo0'],[9.5,13,'stack'],[13,23,'solo0']])

    def test_enrolled_voice_decides_only_with_similarity_and_margin(self):
        a,b=np.array([1.,0,0]),np.array([0,1.,0]); unit=lambda v:v/np.linalg.norm(v)
        chunks=[unit(a+.2*b), unit(a+b), np.array([0,0,1.]), unit(b+.1*a)]  # A claro, empate, estranho, B claro
        self.assertEqual(list(match_voices(chunks,[a,b])), [0,-1,-1,1])
        self.assertEqual(list(match_voices(chunks[:1],[a])), [0])
        self.assertEqual(len(match_voices([],[a,b])), 0)

if __name__=='__main__': unittest.main()
