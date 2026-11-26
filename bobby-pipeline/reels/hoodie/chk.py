import sys,numpy as np,subprocess
from faster_whisper import WhisperModel
m=WhisperModel('medium',compute_type='int8')
for c in sys.argv[1:]:
  a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',c,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
  s,_=m.transcribe(a,word_timestamps=True)
  print(c,round(len(a)/16000,2),'tail',round(float(np.sqrt(np.mean(a[-1600:]**2))),4),'|',' '.join(f'{w.word.strip()}@{w.start:.2f}-{w.end:.2f}' for x in s for w in x.words))
