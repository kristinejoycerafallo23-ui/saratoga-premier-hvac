import os
d=os.path.dirname(os.path.abspath(__file__))
out=os.path.join(d,'..','..','preview')
head=open(d+'/head.html').read(); foot=open(d+'/foot.html').read()
P=[('a','a-underground.html','Preview A · Underground','logo-horizontal-dark.svg','','btn-gold'),
   ('b','b-editorial.html','Preview B · Bold blocks','logo-horizontal-light.svg','','btn-bronze'),
   ('c','c-story.html','Preview C · Scroll story','logo-horizontal-light.svg','','btn-bronze')]
for k,fn,t,logo,h,hb in P:
    r=lambda f: open(d+'/'+k+'.'+f).read()
    html=head.replace('{TITLE}',t).replace('{CSS}',r('css')).replace('{LOGO}',logo).replace('{HDR}',h).replace('{HDRBTN}',hb)+r('body')+foot.replace('{JS}',r('js'))
    for x in 'ABC': html=html.replace('{%s}'%x,' aria-current="page"' if x.lower()==k else '')
    open(os.path.join(out,fn),'w').write(html)
