P=" Hand-painted oil painting animation, soft realistic painted texture, calm natural slow movement, steady camera, stable face, consistent details."
MO={k:v+P for k,v in {
'him':"The old man with round glasses smiles shyly, says one short word, blinks, his eyes shine with tears, he breathes and nods a little. Hair and jasmine flowers move slightly in the evening breeze.",
'her':"The old woman keeps looking to the left the whole time. She leans slightly forward and searches with her eyes, trying to remember, her brow moves, lips part; then she slowly shakes her head a little and softly lowers her gaze. Soft dust floats in the golden light.",
'jas':"The old man's hands gently fix the string of white jasmine into the old woman's silver hair bun. She lowers her eyes and smiles shyly.",
'back':"The old man steps out of the kitchen door into the sunlight, glances back into the house, and walks forward slowly, holding jasmine and a folded umbrella. Banana leaves sway.",
'side':"The old man walks steadily along the white wall of the house with natural slow steps, carrying jasmine and a folded umbrella. Clothes on the line and banana leaves sway in the breeze.",
'photo':"The old wrinkled hand gently strokes the wooden frame of the black-and-white wedding photograph. The photograph itself stays still. Dust floats in the beam of light.",
'forgot':"The old woman slowly moves one finger over the framed photograph in her hands, puzzled, and tilts her head. In the lit doorway behind, the old man slowly lowers his head. The lamp light flickers softly.",
'rings':"The old woman's fingers slowly tighten around the old man's fingers, a tender small movement. The oil lamp flame flickers, warm light moves on the gold rings.",
'prom':"Both stay in the same position, the old man keeps looking down at her. He nods slowly with a loving smile, a tear rolls down his cheek. The old woman keeps looking up at him and begins to smile hopefully. Lamp light flickers softly on their faces.",
'rain':"Heavy rain falls. The old man walks slowly towards the viewer under the black umbrella with natural steps, sheltering the jasmine. Ripples spread in the puddles.",
'end':"Seen from behind, the old woman slowly rests her head on the old man's shoulder. Small white jasmine petals drift down. Palm leaves sway gently, sunlight shimmers.",
}.items()}
MO['promb']="Static locked-off tripod shot, no camera movement, no pan, no zoom; both faces stay in exactly the same place in the frame for the whole shot. The old man on the right gazes down at the old woman and nods very slightly with a loving smile, his lips move as he says two soft words. The old woman on the left keeps gazing up at him, blinks once, and the corners of her mouth slowly lift into a tiny hopeful smile. Lamp flame flickers softly. Hand-painted oil painting animation, very subtle slow movement, stable faces, consistent details."
Z=" Smooth painted animation, stable consistent faces and details, static camera, natural subtle movement."
MO.update({
'n_go':"Night. The young woman in the doorway looks back over her shoulder with worried eyes, blinks, then slowly turns her head away towards the dark corridor and quietly takes one careful step. The phone light flickers softly on her face. Moonlight, the hanging khaki shirt sways very slightly."+Z,
'n_cor':"Night. The woman seen from behind steps into the bright kitchen and slowly pulls the wooden door closed behind her. The beam of warm light on the red floor becomes narrower and narrower until the corridor is almost dark."+Z,
'n_ear':"Night. Extreme tension. The man listens with his ear at the door, breathing slowly, his eyes move from side to side, he swallows, his brows tighten with suspicion and hurt. The strip of warm light on his face trembles as somebody moves behind the door."+Z,
'n_push':"Night. The man seen from behind slowly pushes the wooden door open with his palm. The gap widens and brilliant warm light floods over him and into the corridor, dust glitters in the beam."+Z,
'n_sleep':"Night in the kitchen. The woman sleeps deeply with her head on her arm, breathing slowly, her shoulders rise and fall gently, her eyes stay closed. The lamp flame flickers. On the small phone screen the teacher moves his arm in front of the blackboard. One page of the book lifts softly."+Z,
'n_soft':"Night. The man in the doorway looks at somebody below, his eyes fill with tears, he blinks, one tear runs down his cheek, and his worried face slowly softens into a small loving, ashamed smile."+Z,
'n_tea':"Night. The hand gently sets the glass of hot tea down on the red floor, lets go and slowly pulls back out of the frame. Thick soft steam curls up from the tea. The line of warm light under the door flickers."+Z,
'n_wake':"Night. The woman holds the glass of hot tea, lifts her eyes and looks along the dark corridor, surprised, then a tender curious smile slowly grows on her face. Steam rises from the tea."+Z,
'n_jeep':"Morning. The polished brown shoes step down from the jeep onto the sandy ground one after the other with calm confident steps, small puffs of golden dust rise. The policemen in the blurred background stand still at attention."+Z,
'n_sal':"Morning. The constable holds his salute, standing straight. His eyes slowly widen in shock, they fill with tears, his lips part and tremble slightly, his chest rises with one deep breath."+Z,
'n_off':"Morning. The woman police officer holds her salute, proud and calm, then her eyes fill with tears and a small warm smile slowly grows. Palm leaves sway behind her, sun flare shimmers."+Z,
'n_two':"Morning. The woman officer on the left says a few quiet words with a knowing tender smile. The constable on the right laughs and cries at the same time, a tear runs down his cheek, he nods. Both stay in the same place in the frame. Palm leaves sway."+Z,
'n_end':"Midnight. The woman in uniform smiles tiredly and takes one glass of steaming tea from the man. They look at each other with love. Steam rises from both glasses, fireflies drift in the dark garden, the hanging brass lamp flickers."+Z,
})
Z2=" Static locked-off tripod shot, the faces stay in the same place in the frame."
MO.update({
'n_wake':"Night. The woman sits on the floor holding the glass of hot milky tea with both hands, steam rises, she looks along the dark corridor, blinks, and a tender touched smile slowly grows."+Z2+Z,
'n_jeep':"Morning. Low angle on the officer's leg beside the jeep: the polished brown shoe presses onto the sandy ground, the trouser cloth moves as the officer shifts weight and stands firm, golden dust drifts up. The policemen in the blurred background stand still at attention. Palm leaves sway."+Z,
'n_sal':"Morning. The constable holds his salute, standing straight, mouth closed. He blinks, his wet eyes shine, a tear rolls down his cheek, his chin trembles, his chest rises with one deep breath."+Z2+Z,
'n_off':"Morning. The woman police officer holds her salute, proud and calm, blinks once, a tear rolls down her cheek and her small smile slowly grows warmer. Palm leaves sway behind her."+Z2+Z,
'n_two':"Morning. The woman officer on the left looks at the man and quietly says a few words with a tender smile. The constable on the right smiles through tears, blinks and nods slightly. Palm leaves sway."+Z2+Z,
})
MO.update({
'n_salb':"Morning. The constable stands frozen at attention in a strict military salute for the whole shot: his right hand stays pressed to the edge of his cap and never moves, his arm stays raised. Only his face lives: he blinks slowly, his eyes shine, a tear rolls down, his chin trembles. Palm leaves sway gently."+Z2+Z,
'n_sleepb':"Night in the kitchen. The woman is fast asleep, completely still, only her back and shoulders rise and fall slowly with her breath, her eyes stay closed. Her hand and the pen rest motionless on the book. All books and papers lie still. The lamp flame flickers softly. On the small phone screen the teacher gestures a little."+Z2+Z,
})
MO.update({
'n_gob':"Night. The young woman stands completely still in the doorway, body turned away, looking back over her shoulder, holding her breath. Only her eyes move: she blinks, glances aside and looks back, nervous. The phone light on her face flickers softly. Her feet and body do not move. Curtain of moonlight, the hanging khaki shirt sways very slightly."+Z2+Z,
'n_softb':"Night. The man stands still and looks gently to the side at somebody he loves. Calm face, relaxed forehead, mouth closed. He blinks slowly, a tear rolls down his cheek and his small loving smile stays. His hands are not visible."+Z2+Z,
})
