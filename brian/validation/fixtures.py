from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
for label,sku,n,qty in [('STEEL','M12',123,'1450 t'),('POWER','M12',234,'800000 kWh'),('DIESEL','S45C',345,'500 L'),('ALUMINUM','AL6061',456,'620 t'),('STEEL','M12',567,'UNKNOWN')]:
    im=Image.new('RGB',(980,440),'white')
    d=ImageDraw.Draw(im)
    for i,line in enumerate([f'DOC: TX-{n}',f'SKU: {sku}',f'ITEM: {label}',f'QTY: {qty}']):
        d.text((50,25+i*97),line,font=ImageFont.truetype('arial.ttf',58),fill='#103647')
    im.save(Path('assets')/f'TX-{n}.png')
