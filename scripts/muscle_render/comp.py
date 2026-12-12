import sys, json
from PIL import Image
def comp(pid, fade=0.55):
    info=json.load(open(f'out/{pid}-info.json')); W,H=info['W'],info['H']
    fg=Image.open(f'out/{pid}-fg.png').convert('RGBA')
    base=Image.new('RGBA',fg.size,(255,255,255,255))
    try:
        bg=Image.open(f'out/{pid}-bg.png').convert('RGBA')
        a=bg.getchannel('A').point(lambda x:int(x*fade)); bg.putalpha(a); base.alpha_composite(bg)
    except FileNotFoundError: pass
    base.alpha_composite(fg)
    return base.convert('RGB').resize((W,H),Image.LANCZOS)
if __name__=='__main__':
    for pid in sys.argv[1:]:
        comp(pid).save(f'out/{pid}-comp.png'); print(pid)
