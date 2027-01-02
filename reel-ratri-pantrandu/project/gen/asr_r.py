import torch,json,sys,numpy as np; from scipy.io import wavfile; from scipy.signal import resample_poly
from transformers import WhisperForConditionalGeneration,WhisperProcessor
torch.set_num_threads(4); P=WhisperProcessor.from_pretrained('gen/asr'); M=WhisperForConditionalGeneration.from_pretrained('gen/asr',weights_only=True).eval()
sr,y=wavfile.read('ratri/voice_C.wav'); y=y.astype(np.float32)/32768; y=y.mean(1) if y.ndim>1 else y; y=resample_poly(y,1,sr//16000)
for L in json.load(open('ratri/tl_C.json')):
    x=np.pad(y[int((L['start']-.15)*16000):int((L['end']+.2)*16000)],3000); f=P(x,sampling_rate=16000,return_tensors='pt').input_features
    with torch.inference_mode(): o=M.generate(f,max_new_tokens=300,num_beams=3,forced_decoder_ids=P.get_decoder_prompt_ids(language='ml',task='transcribe'))
    print(L['id'],L['text'],'\n     =>',P.batch_decode(o,skip_special_tokens=True)[0],flush=True)
