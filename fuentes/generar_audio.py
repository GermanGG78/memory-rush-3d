"""Síntesis reproducible y original para Memory Rush 3D.
Dependencias (solo para regenerar): numpy, scipy, ffmpeg con libvorbis.
No utiliza samples, melodías o grabaciones de terceros.
"""
from pathlib import Path
import subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR=32000
ROOT=Path(__file__).resolve().parents[1] / 'assets' / 'audio'
RNG=np.random.default_rng(20261103)

# Síntesis: notas compuestas para este proyecto, no derivadas de pistas externas.
def midi(n): return 440.0 * (2**((n-69)/12))
def osc(freq, t, kind='soft'):
    phase=2*np.pi*freq*t
    if kind == 'sine':return np.sin(phase)
    if kind == 'triangle':return (2/np.pi)*np.arcsin(np.sin(phase))
    if kind == 'bell':return (np.sin(phase)+.39*np.sin(2.01*phase)+.16*np.sin(2.99*phase)) / 1.55
    if kind == 'pluck':return (.75*np.sin(phase)+.20*np.sin(2*phase)+.08*np.sin(3*phase))/1.03
    return (.8*np.sin(phase)+.2*np.sin(2*phase))/1.0

def deposit(a, pos, signal, gain=1., pan=0.):
    """Mix a note into loop with wraparound; pan -1..+1."""
    if a.ndim==1:
        ix=(np.arange(len(signal))+int(pos))%len(a)
        np.add.at(a,ix,signal*gain)
    else:
        ix=(np.arange(len(signal))+int(pos))%len(a)
        left=np.sqrt((1-pan)/2); right=np.sqrt((1+pan)/2)
        np.add.at(a[:,0],ix,signal*gain*left)
        np.add.at(a[:,1],ix,signal*gain*right)

def note(freq, dur, kind='pluck', attack=.010, decay=2.0):
    t=np.arange(round(dur*SR))/SR
    env=(1-np.exp(-t/max(.001,attack)))*np.exp(-decay*t/max(.01,dur))
    return osc(freq,t,kind)*env

def tone_sfx(freqs, dur, gain=.55, decay=3., wave='bell'):
    a=np.zeros(int(SR*dur))
    for start,f,n in freqs:
        x=note(midi(n) if isinstance(n,int) else f, min(.7,dur-start),wave,decay=decay)
        end=min(len(a),int(SR*start)+len(x))
        a[int(SR*start):end] += gain*x[:end-int(SR*start)]
    return a

def synth_loop(bpm, progression, melody, bass_pattern, chime_density):
    beat=60/bpm; bars=len(progression); period=bars*4*beat
    a=np.zeros((round(period*SR),2),dtype=np.float64)
    # Pads in the same harmonic progression, blended across the loop seam.
    for bar, chord in enumerate(progression):
        for off in (0,1,2):
            freq=midi(chord[off])
            dur=beat*4.3
            t=np.arange(round(dur*SR))/SR
            wave=(.8*np.sin(2*np.pi*freq*t)+.20*np.sin(2*np.pi*freq*2*t))
            env=(1-np.exp(-t/.22)) * np.minimum(1.,np.maximum(0, (dur-t)/.72))
            deposit(a,bar*4*beat*SR,wave*env,.028,pan=[-.38,.16,.42][off])
    for bar,chord in enumerate(progression):
        for beatindex in bass_pattern:
            dur=beat*.88; f=midi(chord[0]-12)
            t=np.arange(round(dur*SR))/SR
            shape=np.sin(2*np.pi*f*t)+.17*np.sin(2*np.pi*2*f*t)
            env=(1-np.exp(-t/.009))*np.exp(-4.1*t/dur)
            deposit(a, (bar*4+beatindex)*beat*SR, shape*env,.083,pan=-.12)
    for step,(on,n) in enumerate(melody):
        if n is None:continue
        dur=beat*(.7 if step%3 else 1.1)
        signal=note(midi(n), dur,'pluck',decay=2.25)
        deposit(a, on*beat*SR, signal, .070 if step%4 else .092,pan=.34 if step%2 else -.25)
    # Soft finger drum accents for rhythm. Deterministic noise, no external samples.
    for beatidx in range(bars*4):
        if beatidx%4 in (0,2):
            t=np.arange(round(.115*SR))/SR
            kick=np.sin(2*np.pi*(93-48*(t/.115))*t)*np.exp(-45*t)
            deposit(a,beatidx*beat*SR,kick,.072,pan=0)
        if beatidx%2==1:
            t=np.arange(round(.08*SR))/SR
            n=RNG.standard_normal(len(t)); n=sosfilt(butter(2,1000,btype='highpass',fs=SR,output='sos'),n)
            n=n*np.exp(-65*t)
            deposit(a,beatidx*beat*SR,n,.016,pan=.18)
        if beatidx%chime_density==0:
            t=np.arange(round(.12*SR))/SR
            n=RNG.standard_normal(len(t)) * np.exp(-44*t)
            deposit(a,beatidx*beat*SR,n,.007,pan=(-1)**beatidx*.55)
    # Microcrossfade samples across seam, preserving continuity while looping.
    cf=min(round(.07*SR),len(a)//4)
    if cf:
        w=np.linspace(0,1,cf)[:,None]
        blended=a[-cf:,:]*(1-w)+a[:cf,:]*w
        a[-cf:,:]=blended
        a[:cf,:]=blended
    return a

def pitch_slide(start,end,dur,power=2.0):
    t=np.arange(round(SR*dur))/SR
    freq=start+(end-start)*(t/dur)**power
    phase=2*np.pi*np.cumsum(freq)/SR
    return np.sin(phase)

def enveloped(a,att=.005,release=.08):
    b=a.astype(float).copy(); n=len(b)
    a_len=min(round(att*SR),n//3); r_len=min(round(release*SR),n//3)
    if a_len:
        ramp=np.linspace(0,1,a_len)
        b[:a_len]*=ramp[:,None] if b.ndim==2 else ramp
    if r_len:
        ramp=np.linspace(1,0,r_len)
        b[-r_len:]*=ramp[:,None] if b.ndim==2 else ramp
    return b

def hp_noise(dur,cutoff=700):
    n=RNG.standard_normal(round(dur*SR)); return sosfilt(butter(2,cutoff,fs=SR,btype='highpass',output='sos'),n)

def make_sfx(key):
    if key=='boton':
        a=.37*note(850,.15,'bell',decay=5)+.0
    elif key=='carta_voltear':
        d=.29;t=np.arange(round(d*SR))/SR
        a=.17*hp_noise(d,450)*np.exp(-20*t)+.22*pitch_slide(420,740,d)*np.exp(-10*t)
    elif key=='pareja_correcta':
        d=.76;a=np.zeros(round(d*SR))
        for pos,n in [(.00,76),(.13,79),(.29,83),(.44,88)]:
            s=note(midi(n),.32,'bell',decay=3)
            a[int(pos*SR):int(pos*SR)+len(s)] += .24*s
    elif key=='pareja_incorrecta':
        d=.49;t=np.arange(round(d*SR))/SR
        a=.27*pitch_slide(390,220,d,1.05)*np.exp(-3.2*t/d)
        a+=.026*hp_noise(d,600)*np.exp(-12*t)
    elif key=='cronometro_urgente':
        d=.19;t=np.arange(round(d*SR))/SR
        a=.39*(np.sin(2*np.pi*900*t)+.16*np.sin(2*np.pi*1800*t))*np.exp(-12.0*t)
    elif key=='nivel_completado':
        d=1.65;a=np.zeros(round(d*SR))
        for pos,n in [(.0,67),(.14,71),(.28,74),(.44,79),(.72,83),(.94,86)]:
            s=note(midi(n),.54,'bell',decay=2.5)
            a[int(pos*SR):int(pos*SR)+len(s)] += .22*s
    elif key=='pausa':
        d=.27;t=np.arange(round(d*SR))/SR
        a=.31*pitch_slide(620,410,d)*np.exp(-8*t)
    elif key=='reanudar':
        d=.24;t=np.arange(round(d*SR))/SR
        a=.28*pitch_slide(450,710,d)*np.exp(-10*t)
    else:raise ValueError(key)
    return enveloped(a,release=min(.06,len(a)/SR/3))

def result_theme(victory):
    if victory:
        notes=[(0,72,.48),(.18,76,.48),(.36,79,.48),(.62,84,.65),(.96,88,1.1),(1.31,84,.70),(1.72,91,1.06)]
        dur=3.4
    else:
        notes=[(0,69,.44),(.30,65,.54),(.65,62,.57),(1.03,57,1.1)]
        dur=2.8
    a=np.zeros((round(dur*SR),2))
    for i,(pos,n,length) in enumerate(notes):
        signal=note(midi(n),length,'bell',decay=2.4)
        deposit(a,round(pos*SR),signal,.23,pan=(.25 if i%2 else -.25))
    a=enveloped(a,release=.28)
    return a

def export_ogg(relative,arr,music=False):
    relative=Path(relative)
    dst=ROOT/relative; dst.parent.mkdir(parents=True,exist_ok=True)
    tmp=dst.with_suffix('.tmp.wav')
    a=arr.astype(np.float64)
    if a.ndim==1:a=a[:,None]
    # Balanced peak, moderate loudness (avoid abrupt high levels).
    peak=max(np.max(np.abs(a)),.01)
    a=np.tanh(a/(peak)*.66)/np.tanh(.66)*(.65 if music else .68)
    x=np.clip(a*32767,-32767,32767).astype(np.int16)
    wavfile.write(tmp,SR,x)
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(tmp),'-c:a','libvorbis','-q:a','5' if music else '4',str(dst)],check=True)
    tmp.unlink()
    duration=len(arr)/SR
    return (str(relative).replace('\\','/'),round(duration,2),round(dst.stat().st_size/1024,1))

if __name__=='__main__':
    menu_chords=[(60,64,67),(57,60,64),(65,69,72),(67,71,74)]*2
    menu_melody=list(zip(
       [0,1,2.5,4,5.5,7,8,9,10.5,12,13.5,15,16,17.5,19,20,21.5,23,24.5,26,27,28.5,30],
       [72,76,74,71,72,76,77,74,72,76,79,77,76,74,72,74,76,79,77,76,74,72,72]))
    game_chords=[(62,65,69),(65,69,72),(60,64,67),(67,71,74)]*3
    game_melody=list(zip(
      [0,1,2,3.5,4,5,6,7,8,9,10,11.5,12,13,14.5,15.5,16,17,18,19.5,20.5,22,23,24,25,26.5,27.5,28.5,29.5,31,32.5,33.5,35,36,37.5,39,40,41,42,43.5,44.5,46,47],
      [74,77,81,79,77,74,72,74,76,79,83,81,79,76,74,72,74,77,81,79,77,74,72,74,76,79,83,81,79,76,74,72,74,77,79,81,83,81,79,76,74,72,74]))
    items=[]
    items.append(export_ogg('musica/menu_loop.ogg',synth_loop(85,menu_chords,menu_melody,[0,2.5],4),True))
    items.append(export_ogg('musica/partida_loop.ogg',synth_loop(108,game_chords,game_melody,[0,2],2),True))
    items.append(export_ogg('musica/victoria.ogg',result_theme(True),True))
    items.append(export_ogg('musica/derrota.ogg',result_theme(False),True))
    for name in ['boton','carta_voltear','pareja_correcta','pareja_incorrecta','cronometro_urgente','nivel_completado','pausa','reanudar']:
        items.append(export_ogg(f'efectos/{name}.ogg',make_sfx(name),False))
    print('ARCHIVO | DURACION(s) | TAMANO KiB')
    for r in items:print(*r,sep=' | ')
