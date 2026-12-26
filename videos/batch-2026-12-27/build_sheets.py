"""Writes sheets/<n>-<film>.md, ideas.md and research.md's ranking from content.py + timing data."""
import json,os
from content import F,DATE,CREDIT
H=os.path.dirname(os.path.abspath(__file__)); os.makedirs(H+'/sheets',exist_ok=True)
def ytdesc(d): return d['desc']+"\n\nSources:\n"+"\n".join(d['src'])+"\n\n"+CREDIT+"\n\n"+' '.join(d['yt_h'])
def igcap(d): return '\n\n'.join([d['ig_hook'],d['ig'],d['ig_q'],CREDIT,' '.join(d['ig_h'])])
def main():
    idea=['# Hooks and titles considered\n']
    for k,d in F.items():
        lines=json.load(open(f'{H}/source/{k}/lines.json')); s=[f"# Film {d['n']:02d}: {d['name']}\n",f"**Slot:** {DATE}, {d['ist']} IST ({d['utc']}) on YouTube Shorts and Instagram Reels\n",f"**Hook:** {d['openings'][0][0]}  \n**Opening image:** {d['openings'][0][1]}\n",f"**Cover line:** {d['cover']}  \n**Cover still:** `../covers/{k}.jpg` (video frame at {d['cover_t']:.2f} s)  \n**Comment prompt (draft only, not posted):** {d['comment']}\n",'## Narration\n','| Time | Line |','|---|---|']
        s+=[f"| {l['start']:.2f}–{l['start']+l['dur']:.2f} s | {l['text']} |" for l in lines]
        s+=['\n## YouTube\n',f"**Title:** {d['title']} ({len(d['title'])} characters)  \n**Alternatives:** {d['alts'][0]} / {d['alts'][1]}\n",'```',ytdesc(d),'```',f"**Keywords:** {', '.join(d['tags'])}\n",'Language: English. Not made for kids. Category: Education.\n','## Instagram\n','```',igcap(d),'```\n','Hashtags describe the topic; none is claimed to be trending.\n','## Claims and sources\n']+[f"- {a}. *{b}*" for a,b in d['claims']]+['',f"**Simplifications:** {d['simpl']}\n",'## Opening comparison (editorial comparison, not an audience test)\n']+[f"{i+1}. \"{a}\" with: {b}" for i,(a,b) in enumerate(d['openings'])]+['',f"Rendered: {d['ab'][0]} / {d['ab'][1]}. **Chosen: {d['ab'][2]}**",'',"Both were viewed as frame strips at phone size without sound. They share the same narration; I could not listen, so the sound pass was limited to checking levels and timing.\n"]
        open(f"{H}/sheets/{d['n']:02d}-{k}.md",'w').write('\n'.join(s))
        idea+=[f"\n## Film {d['n']:02d}: {d['name']}\n",'### 20 hooks\n']+[f'{i+1}. {x}' for i,x in enumerate(d['hooks'])]+['\n### 15 titles\n']+[f'{i+1}. {x}' for i,x in enumerate(d['titles'])]
    open(H+'/ideas.md','w').write('\n'.join(idea)+'\n')
if __name__=='__main__': main()
