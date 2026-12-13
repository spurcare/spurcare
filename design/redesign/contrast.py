def lum(h):
    h=h.lstrip('#'); r,g,b=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    f=lambda c: c/12.92 if c<=0.03928 else ((c+0.055)/1.055)**2.4
    return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b)
def cr(a,b):
    la,lb=sorted([lum(a),lum(b)],reverse=True); return (la+0.05)/(lb+0.05)
P={'ivory':'#FAF6F1','espresso':'#2B2220','rose':'#D9A9A0','gold':'#C6A76E','taupe':'#D8CEC4','berry':'#7A2E44','white':'#FFFFFF'}
# candidate additions
C={'rose_tint':'#F6EAE6','greige_tint':'#F1ECE6','muted':'#6B5D57','muted2':'#75665F','gold_text':'#8A6A2F','gold_text2':'#7D5F28',
   'terra':'#B4573C','terra2':'#A9533A','terra_soft':'#C97B5D','berry_hover':'#5F2235','input_border':'#9A8B81','input_border2':'#8C7D73','line':'#E6DED5'}
A={**P,**C}
pairs=[('espresso','ivory'),('espresso','white'),('espresso','rose'),('espresso','taupe'),('espresso','rose_tint'),('espresso','greige_tint'),
('white','berry'),('ivory','berry'),('white','berry_hover'),('berry','ivory'),('berry','rose_tint'),('berry','white'),
('rose','ivory'),('gold','ivory'),('taupe','ivory'),('white','rose'),('white','gold'),('espresso','gold'),
('muted','ivory'),('muted','rose_tint'),('muted','taupe'),('muted2','ivory'),('gold_text','ivory'),('gold_text2','ivory'),('gold_text','rose_tint'),
('terra','ivory'),('terra2','ivory'),('terra','rose_tint'),('terra_soft','ivory'),('white','terra'),('white','terra2'),
('input_border','ivory'),('input_border2','ivory'),('line','ivory'),('berry','espresso')]
for a,b in pairs:
    r=cr(A[a],A[b]); lvl='AAA' if r>=7 else 'AA' if r>=4.5 else 'AA-large/UI' if r>=3 else 'FAIL'
    print(f"{a:12s} {A[a]} on {b:12s} {A[b]}  {r:5.2f}  {lvl}")
