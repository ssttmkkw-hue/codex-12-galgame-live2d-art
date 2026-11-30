"""Build standalone SVG layers, expression portraits and the offline preview data."""

import argparse
import json
from pathlib import Path

from designs import BACK_STRANDS, CAST, FRINGES, HAIR_SWAY

ROOT = Path(__file__).resolve().parents[1]
BOX = "0 0 420 650"
EXPRESSIONS = {
    "neutral": "平常", "smile": "微笑", "happy": "开心", "shy": "害羞",
    "angry": "生气", "surprise": "惊讶", "sad": "悲伤", "blink": "眨眼",
    "wink": "俏皮眨眼", "thoughtful": "若有所思",
    "relieved": "释然", "focused": "认真",
    "worried": "担心", "determined": "下定决心",
    "puzzled": "疑惑", "tearful": "忍泪",
    "knowing": "会心一笑", "squint": "眯眼笑",
    "sleepy": "困倦", "awkward": "尴尬一笑",
    "pout": "赌气", "delighted": "惊喜",
    "skeptical": "半信半疑", "flustered": "慌张",
    "listening": "专注倾听", "tearful_smile": "含泪微笑",
    "stifled_laugh": "忍笑", "sigh": "轻叹",
    "realization": "恍然大悟", "wry_smile": "苦笑",
    "hesitant": "欲言又止", "proud": "小得意",
    "called": "闻声回望", "soft_laugh": "轻声笑",
    "anticipation": "期待",
    "assent": "认真点头",
    "sheepish": "难为情地移开视线",
    "encourage": "轻声鼓励",
}
CLOSED_EXPRESSIONS = {"blink", "happy", "relieved", "squint", "sleepy", "stifled_laugh", "sigh"}
RIG = {
    "ParamAngleX": [-30, 0, 30], "ParamAngleY": [-30, 0, 30],
    "ParamAngleZ": [-30, 0, 30], "ParamBreath": [0, 0, 1],
    "ParamEyeLOpen": [0, 1, 1], "ParamEyeROpen": [0, 1, 1],
    "ParamEyeBallX": [-1, 0, 1], "ParamEyeBallY": [-1, 0, 1],
    "ParamMouthOpenY": [0, 0, 1], "ParamMouthForm": [-1, 0, 1],
}


def path(d, fill, stroke="none", width=1.5, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def line(d, color, width=1.5, extra=""):
    return path(d, "none", color, width, extra)


def ellipse(x, y, rx, ry, color, extra=""):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{color}" {extra}/>'


def gradient(name, stops, x2="75%", y2="100%"):
    points = "".join(f'<stop offset="{offset}%" stop-color="{color}" stop-opacity="{opacity}"/>'
                     for offset, color, opacity in stops)
    return f'<linearGradient id="{name}" x2="{x2}" y2="{y2}">{points}</linearGradient>'


def hue(name):
    return f"url(#{name})"


def wrap(defs, art, title):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{BOX}" width="420" height="650" role="img"><title>{title}</title><defs>{defs}</defs>{art}</svg>\n'


def make_character(index, design):
    cid, name, age, personality, story, outfit, hairstyle, colors, rear, style = design
    hair, shadow, light, cloth, trim, bottom, iris = colors
    ink = "#64474d"
    skinink = "#a96c68"
    skin = hue("skin")
    hg, cg, bg, tg = map(hue, ("hair", "cloth", "bottom", "trim"))
    defs = (
        gradient("skin", [(0,"#fff0d7",1),(60,"#ffd9c3",1),(100,"#eca994",1)]) +
        gradient("hair", [(0,light,1),(30,hair,1),(100,shadow,1)]) +
        gradient("cloth", [(0,"#fff2ce",1),(31,cloth,1),(100,bottom,1)]) +
        gradient("bottom", [(0,cloth,1),(48,bottom,1),(100,"#3c3545",1)]) +
        gradient("trim", [(0,"#fffbee",1),(56,trim,1),(100,"#c8a695",1)]) +
        gradient("iris", [(0,"#342a40",1),(52,iris,1),(100,"#ffdb9d",1)], "0%", "100%") +
        gradient("iris-shadow", [(0,"#2b2236",.65),(65,"#423044",0)], "0%", "100%") +
        gradient("eye-white", [(0,"#c79fac",1),(52,"#fff7f0",1),(100,"#fffcf3",1)], "0%", "100%") +
        gradient("shine", [(0,light,0),(44,light,.68),(69,light,.23),(100,light,0)],"100%","45%") +
        gradient("cloth-light", [(0,"#fff2ce",.58),(54,"#ffe4be",.24),(100,"#ffd7b5",0)],"100%","100%") +
        '<radialGradient id="blush"><stop stop-color="#ed8187" stop-opacity=".72"/><stop offset="100%" stop-color="#ed8187" stop-opacity="0"/></radialGradient>' +
        '<clipPath id="fringe-mask">' + path(FRINGES[index], "#fff") + '</clipPath>'
    )
    layers = []

    def add(key, part, art, pivot, group="body", variants=None):
        layers.append(dict(id=key, part=part, pivot=pivot, group=group,
                           art=art, variants=variants or {}))

    defs += (
        gradient("hair-rim", [(0,"#ffe4b0",.8),(45,light,.32),(75,light,0)]) +
        f'<clipPath id="rear-mask">{path(rear,"#fff")}</clipPath>'
    )
    add("hair_back", "后发", path(rear,hg,shadow,2) +
        '<g clip-path="url(#rear-mask)">' +
        line(rear,hue("hair-rim"),5) +
        line(BACK_STRANDS[index],hue("hair-rim"),5.2,'opacity=".56"') +
        line(BACK_STRANDS[index],light,1.55,'opacity=".61"') + "</g>",
        [210,135],"head")
    skirt = style in {"shirt","cardigan","overall","vest"}
    hem_light = gradient("hem-light", [(0,"#ffdfad",.32),(100,"#ffdfad",0)],"100%","35%")
    if skirt:
        skirt_shape = "M126 450Q207 469 289 450L329 621Q210 658 87 621Z"
        lower = f'<defs>{hem_light}<clipPath id="skirt-mask">{path(skirt_shape,"#fff")}</clipPath></defs>'
        lower += path(skirt_shape,bg,ink,2) + '<g clip-path="url(#skirt-mask)">'
        for x, end in [(137,105),(156,137),(181,172),(211,212),(240,251),(265,290),(282,314)]:
            lower += path(f"M{x} 472Q{x-2} 537 {end} 623l12 2Q{x+3} 537 {x} 472Z",
                          "#333043", extra='opacity=".26"')
            lower += path(f"M{x-1} 480Q{x-4} 535 {end-2} 621l-7 -2Q{x-8} 538 {x-1} 480Z",
                          hue("hem-light"))
        lower += line("M103 595Q148 608 192 612M115 617Q142 625 164 628",
                      "#ffe6c1",1.15,'opacity=".57"')
        lower += line("M94 603Q209 640 323 603",ink,1.3,'opacity=".46"')
        lower += line("M92 609Q210 648 325 609",trim,2,'opacity=".55"') + "</g>"
    else:
        lower = '<defs>' + hem_light + '</defs>'
        lower += path("M125 450Q210 473 293 450L314 632L220 640L211 552L201 640L106 632Z",bg,ink,2)
        lower += path("M149 479Q144 548 129 620L149 622Q158 566 149 479Z",hue("hem-light"))
        lower += path("M244 485Q245 577 257 629L268 628Q251 568 244 485Z",
                      hue("hem-light"),extra='opacity=".57"')
        lower += line("M180 508Q190 523 202 526M219 527Q234 522 241 510M158 606Q179 612 193 609",
                      ink,1.35,'opacity=".39"')
        lower += line("M210 479L211 552M133 491L121 625M286 490L301 625M167 533L157 624M255 534L266 625",trim,1.8,'opacity=".35"')
        lower += line("M139 496Q136 550 125 605M230 551Q231 582 235 603",
                      "#ffe6c1",1.2,'opacity=".49"')
        lower += line("M110 623L198 631M224 631L310 623",ink,2)
        if style == "jacket":
            lower += path("M113 537L161 544L155 580L110 574ZM114 529L165 536L162 547L112 540Z",bg,ink)
        if style == "sport":
            lower += line("M125 490L112 626M294 490L308 626",trim,3)
    add("bottom","裙装" if skirt else "裤装",lower,[210,472])
    add("body","躯干与颈部",path("M181 241L178 281Q164 292 121 308L118 455Q205 499 301 459L300 309Q251 289 242 279L239 241Z",skin,skinink,2) +
        path("M180 248Q212 273 240 249L242 279Q213 283 179 271Z","#de988e"),
        [210,443])
    for side, tx in (("right",""),("left",' transform="translate(420 0) scale(-1 1)"')):
        add(f"arm_{side}","右臂与手" if not tx else "左臂与手",f"<g{tx}>" +
            path("M117 310Q94 316 88 357L74 489Q67 510 71 531L76 545Q81 553 85 546Q92 555 96 547Q102 554 107 544L113 519Q123 521 124 511L114 487L148 348Z",skin,skinink,2) +
            line("M81 543L83 524M92 547L94 527M103 543L106 526",skinink,1.2) + "</g>",
            [126 if not tx else 294,326],side)
        sleeve_material = tg if style in {"vest","work"} else cg
        add(f"sleeve_{side}","右袖" if not tx else "左袖",f"<g{tx}>" +
            path("M131 300Q99 305 89 342Q76 390 72 495Q91 514 120 500L146 385Q158 344 147 313Z",sleeve_material,ink,2) +
            path("M133 327Q140 384 117 464L110 499L122 491L146 384Q157 352 148 320Z",bottom,extra='opacity=".26"') +
            path("M106 333Q97 354 91 385Q105 372 114 343Q117 333 124 321Q112 325 106 333Z",hue("cloth-light"),extra='opacity=".75"' if not tx else 'opacity=".36"') +
            line("M89 374Q97 389 111 390M82 437Q97 447 110 443M77 478Q94 487 115 480",ink,1.5,'opacity=".32"') +
            path("M84 427Q91 437 107 440Q91 442 84 433Z",hue("cloth-light"),
                 extra='opacity=".78"' if not tx else 'opacity=".36"') +
            path("M73 489Q93 504 121 490L119 506Q93 521 72 503Z",tg,ink,1.4) +
            line("M81 495L80 507M90 499L89 511M99 499L98 512M108 497L107 509",ink,1,'opacity=".32"') +
            line("M76 493Q92 504 114 495","#fff2d7",1.25,'opacity=".58"' if not tx else 'opacity=".25"') +
            (line("M103 323Q83 405 79 481",trim,3) if style=="sport" else "") + "</g>",
            [126 if not tx else 294,326],side)
    shell = "M178 282Q151 294 119 303Q119 349 130 383L116 472Q210 492 304 472L291 383Q302 340 301 303Q265 294 243 282Z"
    if style in {"vest","work"}:
        shell = "M171 287L149 293Q153 340 128 369L116 472Q210 493 304 472L292 369Q267 340 271 293L249 287L210 353Z"
    top = path(shell,cg,ink,2) + path("M126 389Q164 411 139 472L118 470ZM292 378Q277 418 301 471L278 480Z",bottom,extra='opacity=".24"')
    top += line("M123 455Q205 472 296 455M143 375Q152 381 166 382M253 382Q268 382 282 375",trim,2,'opacity=".48"')
    detail = ""
    if style in {"jacket","cardigan","coat","sport","work"}:
        detail += path("M178 283Q211 294 242 283L251 310L235 478Q211 487 189 478L173 309Z",tg,ink)
        if style in {"sport","work"}:
            detail += path(shell,cg,ink,2) + line("M210 321L210 479",trim,3)
        if style == "coat":
            detail += path("M175 284L152 310L166 329L155 344L189 404L188 329ZM245 284L266 307L253 329L267 343L234 404L234 328Z",cg,ink)
        if style in {"cardigan","coat","work"}:
            for y in (376,401,427,453):
                detail += ellipse(216,y,3.5,3.5,trim,f'stroke="{ink}"')
        if style in {"jacket","sport","work","coat"}:
            detail += line("M141 418L174 398M247 399L278 418",ink,2.8)
        if style == "cardigan":
            for x in (148,165,258,275):
                detail += line(f"M{x} 339q-8 9 0 18t0 18t0 18t0 18t0 18t0 18",trim,1.5,'opacity=".72"')
    if style in {"shirt","vest"}:
        detail += line("M207 350V472",trim,2,'opacity=".7"')
        for y in (370,393,416,439,461):
            detail += ellipse(213,y,2.4,2.4,trim)
        if style == "vest":
            for y in range(370,464,12):
                detail += line(f"M145 {y}q62 13 130 0",trim,1,'opacity=".23"')
        else:
            detail += path("M244 363L279 360L277 396L249 398Z",cg,ink,1.2) + line("M246 367L278 365",trim,1.2)
    if style == "overall":
        detail += path("M147 301L163 297L176 369L244 369L257 297L273 301L260 375L283 467Q210 498 137 467L160 375Z",bg,ink,2)
        detail += path("M180 395H240L233 436Q209 449 187 436Z",bg,trim,1.5)
        detail += ellipse(168,371,5,5,trim) + ellipse(252,371,5,5,trim)
    if style == "jacket":
        detail += path("M138 336Q146 326 158 332Q155 343 143 345Z",tg,ink,1)
        detail += line("M139 345l15 -10",ink,1.1)
    elif style == "sport":
        detail += line("M263 330l9 -5l7 7m-16 4l9 -5l7 7",trim,1.8)
    elif style == "coat":
        detail += line("M134 307l22 -8m109 0l22 8",trim,2.2)
    elif style == "work":
        detail += path("M245 358L277 356L275 388L249 391Z",cg,ink,1.25)
        detail += line("M249 362l25 -2m-23 23l21 -2",trim,1.25,'opacity=".55"')
    defs += f'<clipPath id="top-mask">{path(shell,"#fff")}</clipPath>'
    detail += ('<g clip-path="url(#top-mask)">' +
               path("M118 301Q146 299 174 293Q151 311 140 340Q128 371 131 389Q114 361 118 301Z",hue("cloth-light")) +
               path("M121 435Q148 447 181 446Q153 455 119 446Z",hue("cloth-light")) +
               line("M134 419Q140 426 156 429M272 433Q288 430 295 420",bottom,1.35,'opacity=".36"') +
               "</g>")
    add("top","上衣与车线",top+detail,[210,451])
    collars = {
        "jacket": "M175 281Q209 307 244 281L255 300Q211 334 164 300Z",
        "shirt": "M177 280L211 300L243 280L262 303L233 332L211 309L186 332L159 304Z",
        "cardigan": "M178 273Q210 285 242 273L249 298Q210 321 171 298Z",
        "sport": "M176 271Q210 281 244 271L254 303L210 323L166 303Z",
        "overall": "M175 281Q209 306 244 281L263 300Q251 328 210 336Q167 326 158 302Z",
        "coat": "M177 270Q207 282 243 270L245 307Q210 322 174 307Z",
        "vest": "M176 281L210 299L244 281L259 299L231 327L210 308L189 327L161 299Z",
        "work": "M173 281L210 301L247 281L260 299L237 332L210 312L184 332L159 300Z",
    }
    collar = path(collars[style],cg if style=="sport" else tg,ink,1.7)
    if style == "overall":
        collar += line("M181 314Q178 336 183 351M239 314Q240 333 235 351","#fff2de",3)
    elif style in {"jacket","cardigan","coat"}:
        collar += line("M182 292Q209 306 238 291",ink,1.2,'opacity=".45"')
    elif style == "sport":
        collar += line("M210 280V323",trim,3)
    elif style == "vest":
        collar += path("M204 311L216 311L222 335L210 344L199 335Z",bg,ink)
    collar_edges = {
        "jacket": "M178 286Q207 310 237 290",
        "shirt": "M177 285L205 301L186 324",
        "cardigan": "M181 278Q207 289 235 279",
        "sport": "M180 276Q193 279 205 280M215 280Q226 280 240 276",
        "overall": "M174 287Q186 301 209 305Q228 303 241 289",
        "coat": "M181 275Q206 285 239 275",
        "vest": "M177 286L205 301L190 320",
        "work": "M174 286L205 303L185 325",
    }
    collar += line(collar_edges[style],"#fff4d6",1.45,'opacity=".72"')
    add("collar","衣领与领饰",collar,[210,290])

    cheek = [0,-3,3,-2,4,-2,0,1][index]
    face_shape = f"M115 151Q117 97 210 95Q304 96 306 150L303 191C302 231 {244+cheek} 268 215 274Q206 277 197 273C{157-cheek} 263 118 232 116 195Z"
    face = ("<defs>" +
            gradient("face-light", [(0,"#fff5d9",.82),(48,"#fff0d5",.38),(81,"#ffd9c4",0)]) +
            gradient("jaw-light", [(0,"#ffe7ca",.05),(55,"#ffe7ce",.76),(100,"#ffe7ce",0)],"100%","25%") +
            gradient("face-bounce", [(0,"#ffcdab",0),(39,"#ffcdab",0),(79,"#e78f83",.34),(100,"#ffc6a7",.48)],"100%","56%") +
            '<radialGradient id="cheek-light"><stop stop-color="#fff5dc" stop-opacity=".72"/>'
            '<stop offset="100%" stop-color="#fff5dc" stop-opacity="0"/></radialGradient>' +
            "</defs>" +
            path("M116 172C96 162 94 185 101 203Q107 221 124 218M304 172C324 162 326 185 319 203Q313 221 296 218",skin,skinink,1.7) +
            line("M104 181Q113 178 119 196M316 181Q307 178 301 196",skinink,1.3) +
            path(face_shape,skin) +
            path(face_shape,hue("face-light")) +
            path(face_shape,hue("face-bounce"),skinink,1.9) +
            path("M117 155Q139 130 165 126Q195 148 221 121Q255 131 304 168L305 151Q297 99 210 95Q122 98 117 151Z","#ce8a83",extra='opacity=".3"') +
            line(f"M133 224Q{159-cheek} 262 201 270Q212 273 229 267",hue("jaw-light"),2.4) +
            ellipse(147,214,23,10,hue("cheek-light"),'transform="rotate(18 147 214)"') +
            ellipse(266,215,18,8,hue("cheek-light"),'opacity=".55" transform="rotate(-16 266 215)"') +
            ellipse(207,209,4.8,7.5,hue("cheek-light"),'transform="rotate(16 207 209)"') +
            line("M209 209q-3 5 1 7",skinink,1.15,'opacity=".73"') +
            line("M212 214q2 .5 4 -1","#fff6e4",1.45) +
            line("M207 258q7 2 14 -1","#eab1a3",2.5))
    if index == 0:
        for x, y in ((146,208),(151,209),(155,207),(265,207),(269,210),(274,208)):
            face += ellipse(x,y,1.0,.75,"#b47463", 'opacity=".72"')
    if index == 7:
        face += ellipse(273,209,1.7,1.6,"#8d555b")
    add("face","脸与耳",face,[210,258],"head")
    blush = ellipse(149,211,26,12,hue("blush")) + ellipse(271,211,26,12,hue("blush"))
    stronger = blush + ellipse(210,216,76,13,hue("blush"),'opacity=".67"')
    stronger += line("M143 209l-3 5m9 -5l-3 5m9 -4l-3 5m115 -6l-3 5m9 -5l-3 5m9 -4l-3 5","#da737e",1.1)
    add("blush","面颊红晕",f'<g opacity=".48">{blush}</g>',[210,212],"head",
        {"shy":stronger,"happy":blush,"squint":blush,"angry":blush,
         "awkward":f'<g opacity=".8">{stronger}</g>',
         "flustered":stronger,
         "stifled_laugh":f'<g opacity=".75">{stronger}</g>',
         "soft_laugh":f'<g opacity=".96">{stronger}</g>',
         "sheepish":f'<g opacity=".9">{stronger}</g>',
         "encourage":f'<g opacity=".65">{blush}</g>',
         "anticipation":f'<g opacity=".74">{blush}</g>',
         "sigh":f'<g opacity=".22">{blush}</g>',
         "hesitant":f'<g opacity=".52">{stronger}</g>',
         "proud":f'<g opacity=".72">{blush}</g>',
         "wry_smile":f'<g opacity=".4">{stronger}</g>',
         "pout":f'<g opacity=".72">{stronger}</g>',"delighted":f'<g opacity=".86">{blush}</g>',
         "relieved":f'<g opacity=".72">{blush}</g>'})

    for side, mirrored in (("right", False),("left", True)):
        tx = ' transform="translate(420 0) scale(-1 1)"' if mirrored else ""
        group = f"eye_{side}"
        origin = [255 if mirrored else 165, 188]
        label = "左" if mirrored else "右"
        dy = [0,2,-1,0,-2,2,1,1][index]
        rise = [171,176,169,174,168,174,176,172][index]
        shape = f"M137 {184+dy}Q161 {rise-12} 190 {184+dy}Q186 204 164 204Q143 203 137 {184+dy}Z"
        clip = f"aperture-{side}"
        defs += f'<clipPath id="{clip}">' + path(shape,"#fff",extra=tx) + "</clipPath>"
        add(f"sclera_{side}",label+"眼白",f"<g{tx}>"+path(shape,hue("eye-white"))+"</g>",origin,group)
        pupil = (ellipse(165,187,14,18,hue("iris"),'stroke="#59434e" stroke-width="1.2"') +
                ellipse(165,187,13.2,17,hue("iris-shadow")) +
                path("M153 191Q165 197 177 189Q174 201 165 202Q157 201 153 191Z",
                     "#ffcc94",extra='opacity=".23"') +
                path("M153 184Q154 175 161 172Q156 179 156 187Z",
                     "#ffe5bc",extra='opacity=".34"') +
                ellipse(165,185,5.7,9.8,"#38283b") +
                line("M157 197Q165 205 173 198",iris,1.15,'opacity=".8"') +
                path("M155 194Q163 202 175 193Q172 200 165 202Q159 201 155 194Z",
                     "#ffe1ae",extra='opacity=".32"') +
                line("M155 193Q162 203 174 195","#ffe5a6",1.5,'opacity=".82"') +
                line("M155 189l1 3m3 1l1 3m5 -2v3m5 -4l-1 3m5 -7l-1 3","#fff2cf",.85,'opacity=".62"'))
        light_x = 171 if mirrored else 159
        iris_width, iris_height = (
            (1.00,1.03), (.93,.91), (1.03,1.06), (.96,.94),
            (1.06,1.08), (.91,.98), (.97,.91), (1.02,.99),
        )[index]
        iris_scale = f"translate(165 187) scale({iris_width} {iris_height}) translate(-165 -187)"
        shine = (ellipse(light_x,181,5.5,3.8,"#ffe6b4",'opacity=".28"') +
                 ellipse(light_x,181,4.2,3,"#fff9ea") +
                 ellipse(330-light_x,194,2,1.35,"#fff1da") +
                 ellipse(light_x-2,186,1,1,"#fce4bb") +
                 ellipse(165,199,.95,.65,"#fff3d4", 'opacity=".88"') +
                 line("M158 196Q162 199 167 198","#fff0cd",.9,'opacity=".66"'))
        for key, title, art in (("iris","虹膜与瞳孔",pupil),("glint","眼高光",shine)):
            masked = f'<g clip-path="url(#{clip})"><g>'
            eye_art = f'<g{tx}><g transform="{iris_scale}">{art}</g></g>'
            add(f"{key}_{side}",label+title,masked+eye_art+"</g></g>",origin,group,
                {"thoughtful":masked+f'<g transform="translate(4 2)">{eye_art}</g></g></g>',
                 "focused":masked+f'<g transform="translate(0 -2)">{eye_art}</g></g></g>',
                 "worried":masked+f'<g transform="translate(-3 3)">{eye_art}</g></g></g>',
                 "determined":masked+f'<g transform="translate(0 -3)">{eye_art}</g></g></g>',
                 "puzzled":masked+f'<g transform="translate(5 -1)">{eye_art}</g></g></g>',
                 "tearful":masked+f'<g transform="translate(0 2)">{eye_art}</g></g></g>',
                 "awkward":masked+f'<g transform="translate(-5 3)">{eye_art}</g></g></g>',
                 "pout":masked+f'<g transform="translate(5 1)">{eye_art}</g></g></g>',
                 "delighted":masked+f'<g transform="translate(0 -1)">{eye_art}</g></g></g>',
                 "skeptical":masked+f'<g transform="translate(-4 0)">{eye_art}</g></g></g>',
                 "flustered":masked+f'<g transform="translate(2 2)">{eye_art}</g></g></g>',
                 "listening":masked+f'<g transform="translate(3 -2)">{eye_art}</g></g></g>',
                 "tearful_smile":masked+f'<g transform="translate(0 1)">{eye_art}</g></g></g>',
                 "hesitant":masked+f'<g transform="translate(6 4)">{eye_art}</g></g></g>',
                 "proud":masked+f'<g transform="translate(-2 -1)">{eye_art}</g></g></g>',
                 "soft_laugh":masked+f'<g transform="translate(0 1)">{eye_art}</g></g></g>',
                 "sheepish":masked+f'<g transform="translate(-8 4)">{eye_art}</g></g></g>',
                 "encourage":masked+f'<g transform="translate(0 -2)">{eye_art}</g></g></g>',
                 "assent":masked+f'<g transform="translate(0 1)">{eye_art}</g></g></g>',
                 "anticipation":masked+f'<g transform="translate(-1 -4)">{eye_art}</g></g></g>',
                 "called":masked+f'<g transform="translate(7 -2)">{eye_art}</g></g></g>',
                 "knowing":masked+f'<g transform="translate(-2 1)">{eye_art}</g></g></g>'})
        upper = (path(f"M132 {177+dy}Q136 {rise+1} 141 {179+dy}Q163 {rise-14} 191 {183+dy}L192 {187+dy}Q166 {rise-5} 139 {188+dy}Z","#513344") +
                 line(f"M139 {176+dy}l-4 -6m10 5l-3 -6","#654151",1.8))
        closed = line(f"M137 {190+dy}Q163 {203+dy} 190 {188+dy}","#513344",3.3)
        closed += line(f"M139 {191+dy}l-5 -1","#513344",1.6)
        joyful = line("M137 191Q162 170 190 189","#513344",3.5)+line("M141 188l-6 -1","#513344",1.6)
        relaxed = line("M137 190Q161 196 190 188","#513344",2.7)+line("M139 191l-5 -2","#513344",1.5)
        upper += line(f"M144 {175+dy}Q164 {rise-9} 187 {181+dy}",
                      "#c38d91",.85,'opacity=".56"')
        squint = line(f"M137 {190+dy}Q159 {176+dy} 190 {188+dy}","#513344",3.1)
        squint += line(f"M140 {189+dy}l-6 -2m9 0l-3 -3","#654151",1.35)
        sleepy = line(f"M136 {190+dy}Q159 {205+dy} 190 {190+dy}","#513344",2.9)
        sleepy += line(f"M140 {193+dy}l-5 1","#654151",1.35)
        lid_variants = {"blink":f"<g{tx}>{closed}</g>","happy":f"<g{tx}>{joyful}</g>",
                        "relieved":f"<g{tx}>{relaxed}</g>","squint":f"<g{tx}>{squint}</g>",
                        "sleepy":f"<g{tx}>{sleepy}</g>"}
        laugh_lid = line(f"M137 {192+dy}Q159 {174+dy} 190 {188+dy}","#513344",3.2)
        laugh_lid += line(f"M140 {190+dy}l-5 -2","#654151",1.5)
        sigh_lid = line(f"M137 {186+dy}Q157 {203+dy} 190 {191+dy}","#513344",2.5)
        sigh_lid += line(f"M141 {189+dy}l-6 -1","#654151",1.3)
        lid_variants.update(stifled_laugh=f"<g{tx}>{laugh_lid}</g>", sigh=f"<g{tx}>{sigh_lid}</g>")
        if not mirrored:
            lid_variants["wink"] = lid_variants["happy"]
        add(f"lid_upper_{side}",label+"上眼睑",f"<g{tx}>{upper}</g>",origin,group,lid_variants)
        lower_lid = line("M140 193Q151 208 173 203Q183 201 187 194","#b86e74",1.35)
        tears = (line("M142 197Q151 206 162 204M166 204Q175 203 180 200","#fff8ee",1.9) +
                 path("M144 201Q149 206 147 209Q144 212 142 208Q141 206 144 201Z",
                      "#fff3eb","#da9e9f",.65))
        add(f"lid_lower_{side}",label+"下眼睑",f"<g{tx}>{lower_lid}</g>",origin,group,
            {"tearful":f"<g{tx}>{lower_lid}{tears}</g>",
             "tearful_smile":f"<g{tx}>{lower_lid}"+
             line("M146 198Q153 205 163 204M168 204Q174 203 179 201","#fff8ee",1.6)+"</g>"})
        brows = {
            "neutral":"M140 168Q158 158 182 166", "smile":"M140 166Q159 155 181 163",
            "happy":"M140 167Q160 153 182 163", "shy":"M141 169Q164 165 184 159",
            "angry":"M139 159Q162 161 185 173", "surprise":"M139 161Q160 148 185 158",
            "sad":"M139 171Q160 168 184 157", "blink":"M140 167Q158 158 182 166",
            "wink":"M140 163Q159 151 183 161" if mirrored else "M140 167Q159 158 182 166",
            "thoughtful":"M141 168Q159 159 183 164" if mirrored else "M141 166Q160 166 184 171",
            "relieved":"M142 168Q161 162 181 167",
            "focused":"M140 163Q161 160 184 169",
            "worried":"M139 171Q162 169 184 154" if mirrored else "M141 168Q163 166 184 156",
            "determined":"M139 161Q156 159 172 168Q179 171 186 171",
            "puzzled":"M139 162Q155 146 182 156" if mirrored else "M141 170Q161 160 184 168",
            "tearful":"M139 171Q161 174 185 156",
            "knowing":"M141 163Q160 151 182 162" if mirrored else "M140 168Q159 160 182 166",
            "squint":"M141 164Q159 154 182 163",
            "sleepy":"M143 171Q160 167 182 170",
            "awkward":"M141 169Q162 170 182 157" if mirrored else "M140 164Q157 151 181 160",
            "pout":"M141 161Q161 161 183 172" if mirrored else "M141 164Q161 162 183 169",
            "delighted":"M140 160Q159 143 183 154" if mirrored else "M141 160Q160 147 183 156",
            "skeptical":"M139 162Q159 144 182 157" if mirrored else "M141 166Q157 169 183 168",
            "flustered":"M138 167Q161 163 184 151" if mirrored else "M139 167Q161 161 184 153",
            "listening":"M141 166Q159 155 182 160" if mirrored else "M140 166Q160 153 183 162",
            "tearful_smile":"M140 169Q161 170 184 155",
            "stifled_laugh":"M140 167Q156 151 182 162" if mirrored else "M140 167Q156 157 182 164",
            "sigh":"M141 167Q161 167 182 161",
            "realization":"M140 158Q159 143 183 153" if mirrored else "M140 161Q159 149 183 156",
            "hesitant":"M140 169Q159 167 184 155" if mirrored else "M140 171Q159 162 182 161",
            "proud":"M140 163Q157 148 182 160" if mirrored else "M140 165Q157 156 182 163",
            "soft_laugh":"M141 164Q158 151 181 160" if mirrored else "M140 167Q159 153 182 163",
            "sheepish":"M140 166Q157 172 182 159" if mirrored else "M141 170Q158 152 181 163",
            "encourage":"M140 165Q158 155 182 163" if mirrored else "M141 164Q161 151 182 161",
            "assent":"M140 164Q158 158 183 166" if mirrored else "M140 165Q159 157 182 165",
            "anticipation":"M141 161Q160 149 182 158" if mirrored else "M140 162Q159 148 182 160",
            "called":"M139 163Q158 146 183 156" if mirrored else "M140 167Q159 155 183 164",
            "wry_smile":"M140 171Q160 170 183 157" if mirrored else "M141 166Q160 160 183 166",
        }
        shade = shadow if index!=5 else "#81788d"
        brow_art = {key:f"<g{tx}>"+line(d,shade,3.1)+"</g>" for key,d in brows.items()}
        add(f"brow_{side}",label+"眉",brow_art["neutral"],[165 if not mirrored else 255,164],"head",brow_art)

        eye_scales = {
            "realization": 1.18,
            "wry_smile": .64 if mirrored else .78,
            "hesitant": .72 if mirrored else .79,
            "proud": .62 if mirrored else .74,
            "soft_laugh": .43 if mirrored else .56,
            "sheepish": .72 if mirrored else .91,
            "encourage": .77 if mirrored else .81,
            "assent": .84 if mirrored else .87,
            "anticipation": 1.05 if mirrored else 1.10,
            "called": 1.09 if mirrored else .94,
        }
        # Shape the complete eye, including its aperture, without changing the shared pivot.
        for layer in layers:
            if layer["group"] != group:
                continue
            for expression, scale in eye_scales.items():
                y = origin[1]
                transform = f"translate(0 {y}) scale(1 {scale}) translate(0 {-y})"
                art = layer["variants"].get(expression, layer["art"])
                layer["variants"][expression] = art.replace(
                    "<g", f'<g transform="{transform}"', 1
                ) if layer["id"].startswith(("iris_", "glint_")) else (
                    f'<g transform="{transform}">{art}</g>'
                )

    def open_mouth(d, inside):
        return path(d,"#8e495f","#a45b68",1.4) + path(inside,"#eea29d")

    smile = line("M194 229Q208 243 227 227","#ac5964",2.2)
    ajar = open_mouth("M201 230Q210 226 220 230Q219 238 211 238Q203 238 201 230Z","M205 235Q211 231 217 235Q212 239 205 235Z")
    wide = open_mouth("M197 230Q210 224 223 230Q222 249 210 249Q198 247 197 230Z","M201 242Q212 235 220 242Q214 252 201 242Z")
    happy = open_mouth("M193 227Q208 233 228 225Q225 244 211 245Q199 244 193 227Z","M200 240Q213 234 222 239Q213 250 200 240Z")
    add("mouth","口型",line("M199 231Q210 234 221 230","#a76068",2.05),[210,232],"head",
        {"smile":smile, "happy":happy, "shy":line("M200 232q11 7 20 0","#b16c77",1.8),
         "angry":line("M198 236Q209 226 221 233","#9d4d63",2.1), "surprise":wide,
         "sad":line("M199 236Q209 228 221 234","#aa6474",1.9),"ajar":ajar,"open":wide,
         "wink":line("M195 231Q209 241 225 226","#ac5964",2.2),
         "thoughtful":line("M204 234Q211 231 219 233","#a76068",1.8),
         "relieved":line("M198 230Q210 240 223 229","#ac5964",2),
         "listening":line("M201 231Q211 233 220 230","#a76068",1.85),
         "tearful_smile":line("M195 229Q201 235 207 236Q217 239 225 227","#ad5b69",2.15) +
                         line("M207 241q5 1 9 -1","#e7a197",1.05),
         "stifled_laugh":line("M198 229Q202 233 207 232Q218 238 224 225","#a65865",2.2),
         "sigh":open_mouth("M203 232Q211 227 219 232Q219 239 211 240Q204 239 203 232Z",
                           "M206 236Q212 233 217 236Q212 241 206 236Z"),
         "realization":open_mouth("M199 229Q210 224 222 229Q218 242 209 243Q202 242 199 229Z",
                                  "M204 239Q211 234 217 238Q212 245 204 239Z"),
         "hesitant":open_mouth("M204 233Q209 229 218 231Q216 237 211 237Q206 237 204 233Z",
                               "M208 235Q212 233 215 235Q212 237 208 235Z"),
         "proud":line("M195 231Q204 231 209 234Q216 236 226 225","#a65865",2.25) +
                 line("M209 239q5 1 9 -2","#e7a197",1.1),
         "soft_laugh":open_mouth("M193 226Q210 233 227 224Q225 241 211 242Q200 242 193 226Z",
                                 "M201 237Q212 233 222 236Q214 244 201 237Z") +
                      path("M197 228Q211 233 224 226L222 230Q211 235 199 231Z","#fff6e9"),
         "sheepish":line("M198 229Q204 235 212 234Q219 233 222 230","#a65865",2.1) +
                    line("M205 239Q210 241 214 239","#e7a197",1.05,'opacity=".7"'),
         "encourage":open_mouth("M196 229Q208 235 224 226Q220 239 209 240Q200 239 196 229Z",
                                "M203 236Q212 233 218 235Q211 241 203 236Z"),
         "assent":line("M197 230Q209 237 221 229","#a65865",2.15) +
                  line("M207 238Q212 240 216 237","#e7a197",1.05,'opacity=".7"'),
         "anticipation":line("M196 228Q209 241 224 228","#ad5b69",2.1) +
                        line("M205 240Q212 242 217 239","#e7a197",1.05,'opacity=".72"'),
         "called":open_mouth("M203 231Q209 232 219 228Q219 237 212 238Q205 237 203 231Z",
                             "M208 235Q213 233 216 234Q214 238 208 235Z"),
         "wry_smile":line("M196 232Q202 229 210 233Q219 236 225 228","#a65865",2.1) +
                     line("M224 227q2 0 3 2","#b5757c",1),
         "focused":line("M198 233Q209 229 222 232","#9d5360",2.15),
         "worried":open_mouth("M201 235Q206 227 216 229Q221 231 221 236Q210 233 201 235Z",
                              "M205 234Q211 231 217 234Z"),
         "determined":line("M197 234Q210 237 223 231","#9d5360",2.1),
         "puzzled":open_mouth("M206 230Q212 226 218 230Q218 236 213 237Q207 237 206 230Z",
                               "M208 234Q212 232 216 234Q214 237 208 234Z"),
         "tearful":line("M198 237Q202 231 207 233Q210 236 214 233Q218 230 222 236","#aa6474",1.9),
         "knowing":line("M196 231Q210 240 225 226","#ac5964",2.15) +
                   line("M221 225Q225 224 227 228","#b5757c",1.2),
         "squint":line("M193 228Q208 246 228 227","#ac5964",2.35),
         "sleepy":open_mouth("M198 235C198 219 223 219 222 235Q221 245 210 246Q200 246 198 235Z",
                             "M201 239Q211 231 218 239Q211 247 201 239Z"),
         "pout":line("M200 234Q206 229 212 233Q217 235 222 231","#a75a69",2.05) +
                line("M208 239q5 1 9 -1","#e4a396",1.2),
         "skeptical":line("M199 230Q209 232 217 230Q220 230 222 233","#9d5360",2.1),
         "flustered":open_mouth("M199 234Q205 225 211 231Q217 227 222 233Q221 241 211 239Q203 241 199 234Z",
                                 "M204 236Q211 233 218 236Q211 240 204 236Z"),
         "delighted":open_mouth("M195 226Q211 234 226 225Q224 247 211 248Q199 247 195 226Z",
                                "M201 241Q211 235 220 240Q214 249 204 245Z") +
                      path("M198 228Q211 234 223 227L221 232Q210 236 200 232Z","#fff6e9"),
         "awkward":open_mouth("M194 229Q210 237 226 226Q222 241 210 241Q201 241 194 229Z",
                              "M210 237Q216 237 220 233Q216 240 210 237Z") +
                   path("M197 231Q210 237 223 228L220 232Q209 238 200 233Z","#fff5e9")})
    sides = [
        ("M119 130Q101 162 112 184Q123 213 107 247Q141 233 142 202Q138 171 141 152Z","M289 137Q324 164 306 207Q294 231 309 244Q276 235 280 207Q289 176 271 159Z"),
        ("M119 125Q89 154 104 213Q111 239 145 239Q124 213 126 181L140 144Z","M296 128Q333 152 317 217Q309 240 278 242Q298 218 291 182L278 144Z"),
        ("M121 138Q91 169 109 216Q127 261 105 292Q144 270 142 228Q133 188 151 148Z","M290 132Q333 159 309 219Q300 252 321 274Q329 297 309 314Q322 334 302 350Q305 371 283 378Q273 389 267 405Q250 386 263 367Q250 354 269 338Q253 321 276 306Q265 283 283 269Q276 246 283 217Q289 165 267 146Z"),
        ("M121 119Q98 146 108 174L118 171L116 199L128 182L132 159L146 138Z","M291 120Q326 141 313 181L318 178L304 202L296 182L290 162L274 141Z"),
        ("M120 128Q99 160 110 189Q118 209 100 229Q127 230 135 210Q138 193 129 175L143 145Z","M293 126Q325 149 310 185Q301 203 321 227Q290 229 283 204Q279 189 291 171L274 145Z"),
        ("M120 126Q94 152 104 229Q114 304 99 375Q129 360 135 326Q143 279 130 217Q125 178 144 148Z","M293 123Q326 150 312 239Q299 315 320 371Q281 362 276 309Q271 267 286 217Q295 175 269 148Z"),
        ("M118 131Q95 157 113 200Q132 236 109 267Q145 254 144 222Q138 179 150 148Z","M292 132Q323 153 310 197Q295 226 320 257Q281 254 280 222Q281 184 269 150Z"),
        ("M126 123Q92 147 106 184Q124 207 100 232Q83 257 107 274Q126 288 116 308Q149 296 136 273Q119 254 138 234Q153 211 137 184Q125 163 153 143Z","M287 130Q323 144 316 176Q307 205 324 225Q337 247 310 264Q294 278 307 300Q276 292 280 269Q284 257 296 245Q307 232 291 214Q273 194 287 169L269 150Z"),
    ]
    for side, d, x in zip(("right","left"),sides[index],(124,296)):
        accents = ("M120 149Q108 171 118 194","M291 149Q310 168 299 195")
        shine_clip = f"side-{side}-mask"
        defs += f'<clipPath id="{shine_clip}">{path(d,"#fff")}</clipPath>'
        sweep = ("M98 173Q118 157 148 173L148 183Q121 169 99 185Z",
                 "M275 177Q304 165 325 187L325 198Q304 179 275 186Z")
        art = (path(d,hg,shadow,1.8) +
               f'<g clip-path="url(#{shine_clip})">' +
               line(d,hue("hair-rim"),3.8,'opacity=".7"' if side=="right" else 'opacity=".33"') +
               path(sweep[side=="left"],hue("shine"),extra='opacity=".7"') +
               line(accents[side=="left"],light,1.6,'opacity=".58"') + "</g>")
        if index==2 and side=="left":
            art += line("M283 277Q297 292 317 286M277 306Q291 323 308 313M270 338Q285 353 301 349M264 367Q277 378 289 372",shadow,2.2)
            art += path("M265 369Q254 361 252 370Q254 381 270 377Q285 389 289 378Q287 371 265 369Z",tg,ink)
        add(f"hair_{side}","右侧发" if side=="right" else "左侧发",art,[x,142],"head")
    fringe = path(FRINGES[index],hg,shadow,2)
    fringe += '<g clip-path="url(#fringe-mask)">' + line(FRINGES[index],hue("hair-rim"),4.2,'opacity=".66"')
    fringe += path("M89 133Q144 123 175 103Q240 67 331 115L328 132Q263 96 206 118Q151 149 87 149Z",hue("shine"))
    fringe += path("M103 125Q141 115 171 100Q201 85 220 88Q191 94 167 110Q141 124 103 125Z",
                   light,extra='opacity=".38"')
    fringe += path("M233 88Q274 85 309 109Q273 93 237 94Z",light,extra='opacity=".28"')
    fringe += path("M103 134Q133 128 164 112Q145 126 121 135Q110 139 103 137Z",
                   "#ffe5bd",extra='opacity=".31"')
    fringe += path("M242 101Q272 98 305 119Q276 106 254 105Z",
                   "#ffebca",extra='opacity=".28"')
    fringe += line("M133 119Q152 114 171 103M179 100Q194 94 202 92",
                   "#fff2d5",1.2,'opacity=".46"')
    fringe += line("M254 100Q271 103 285 112M290 115l7 4",
                   "#fff2d5",1.05,'opacity=".32"')
    fringe += path("M115 141Q136 136 151 127Q145 134 134 138Q123 142 115 141Z",
                   "#ffedcf",extra='opacity=".27"')
    fringe += path("M215 100Q229 95 246 98Q232 98 217 103Z",
                   "#ffedcf",extra='opacity=".24"')
    # Tapered strands follow each side of the crown and stay inside the cut.
    for n in range(5):
        x = 137 + n*13
        fringe += line(f"M{214+n*3} {65+n*5}Q{x-11} {79+n*9} {x} {151+n*2}",shadow,1.05,'opacity=".38"')
        q = 247+n*13
        fringe += line(f"M{215+n*8} {69+n*2}Q{q-6} {86+n*3} {q} {153+n*3}",light,1.3,'opacity=".45"')
    fringe += "</g>"
    add("hair_front","前发",fringe,[210,100],"head")
    accessory = [
        path("M123 128Q125 111 147 111Q143 127 123 128Z",tg,shadow)+line("M124 128l17 -13",shadow,1),
        line("M282 133l20 12m-22 -5l19 12","#f2eee9",3),
        ellipse(293,127,5,5,trim)+ellipse(302,122,4,4,trim)+ellipse(302,131,4,4,trim),
        line("M112 128Q140 75 213 77Q279 77 305 126",trim,3),
        ellipse(108,176,7,7,trim,f'stroke="{shadow}"')+ellipse(311,176,7,7,trim,f'stroke="{shadow}"'),
        path("M275 126l24 9l-3 7l-24 -9Z","#446e78","#e8e5dc"),
        path("M287 105l16 13l-4 5l-4 -2l-2 5l-4 -3l1 -5l-7 -7Z",tg,shadow),
        path("M129 129l20 -11l6 10l-21 11Z",tg,shadow)+line("M134 130l14 -8",cloth,1),
    ][index]
    # Small warm reflections follow the cut and finish of each accessory.
    accessory_highlight = (
        "M126 121Q132 114 142 113",
        "M284 133l9 5m-12 1l7 4",
        "M290 125q2 -2 4 -2m5 -3q2 -1 4 0m-4 8q2 -1 3 0",
        "M129 105Q155 79 201 78m9 0q5 0 10 1",
        "M103 174q2 -4 6 -3m197 3q2 -4 6 -3",
        "M277 128l16 6",
        "M288 108l10 8",
        "M131 129l17 -10",
    )[index]
    accessory += line(accessory_highlight,"#fff2d3",1.05,'opacity=".8"')
    add("accessory","发饰",accessory,[210,130],"head")
    portrait = export(cid,name,age,personality,story,outfit,hairstyle,colors,defs,layers)
    portrait["hairSway"] = dict(zip(("hair_back", "hair_right", "hair_left"), HAIR_SWAY[index]))
    return portrait


def hidden(key, expression):
    closed = expression in CLOSED_EXPRESSIONS or (expression == "wink" and key.endswith("_right"))
    return closed and key.startswith(("sclera_", "iris_", "glint_", "lid_lower_"))


def export(cid, name, age, personality, story, outfit, hairstyle, colors, defs, layers):
    directory = ROOT / "characters" / cid
    for sub in ("parts", "expressions"):
        (directory / sub).mkdir(parents=True, exist_ok=True)
    layout = []
    for layer in layers:
        key = layer["id"]
        source = f"parts/{key}.svg"
        (directory / source).write_text(wrap(defs,layer["art"],layer["part"]),encoding="utf-8")
        metadata = {field:layer[field] for field in ("id","part","pivot","group")}
        metadata["file"] = source
        metadata["variants"] = {}
        for variant, art in layer["variants"].items():
            if art != layer["art"]:
                source = f"parts/{key}.{variant}.svg"
                (directory / source).write_text(wrap(defs,art,layer["part"]),encoding="utf-8")
                metadata["variants"][variant] = source
        metadata["hiddenIn"] = [expression for expression in EXPRESSIONS if hidden(key,expression)]
        layout.append(metadata)
    for expression, label in EXPRESSIONS.items():
        art = "".join(layer["variants"].get(expression,layer["art"]) for layer in layers if not hidden(layer["id"],expression))
        (directory / "expressions" / f"{expression}.svg").write_text(wrap(defs,art,f"{name} · {label}"),encoding="utf-8")
    stage = {"canvas":[420,650],"origin":"top-left","order":"back-to-front",
             "view":"人物正视图，部件左右按人物自身方向",
             "raster":{"canvas":[840,1300],"pivotScale":2,"directory":"png","extension":".png"},
             "groupPivots":{"head":[210,258],"body":[210,451],"right":[126,326],"left":[294,326],
                            "eye_right":[165,188],"eye_left":[255,188]},
             "parameters":RIG,"expressions":EXPRESSIONS,"layers":layout}
    (directory/"layers.json").write_text(json.dumps(stage,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    palette = "\n".join(f"| {label} | `{color}` |" for label,color in zip(
        ("发色","发影","发丝高光","上装","领饰与滚边","下装","虹膜"), colors))
    school = "高中" if age<=18 else "大学"
    (directory/"character.md").write_text(f"""# {name}

- 年龄与身份：{age} 岁，{school}生
- 性格：{personality}。
- 背景：{story}
- 日常服装：{outfit}。
- 发型：{hairstyle}。

| 用途 | HEX |
| --- | --- |
{palette}

默认半身站姿和 {len(EXPRESSIONS)-1} 张差分见 [expressions/](expressions/)。分层顺序、部件路径和坐标见 [layers.json](layers.json)。[png/](png/) 提供同名的两倍尺寸透明导出。
""",encoding="utf-8")
    return dict(id=cid,name=name,age=age,personality=personality,story=story,
                outfit=outfit,hairstyle=hairstyle,colors=colors,defs=defs,
                groupPivots=stage["groupPivots"],
                layers=[{**layer,"hiddenIn":entry["hiddenIn"]} for layer,entry in zip(layers,layout)])


def render_png(cast):
    from cairosvg import svg2png

    for person in cast:
        directory = ROOT / "characters" / person["id"]
        for sub in ("parts", "expressions"):
            output = directory / "png" / sub
            output.mkdir(parents=True, exist_ok=True)
            for source in sorted((directory / sub).glob("*.svg")):
                svg2png(url=str(source), write_to=str(output / source.with_suffix(".png").name),
                        output_width=840, output_height=1300)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--png", action="store_true", help="also render 2× PNGs with CairoSVG")
    args = parser.parse_args()
    cast = [make_character(index, design) for index,design in enumerate(CAST)]
    bundle = {"expressions":EXPRESSIONS,"closedExpressions":sorted(CLOSED_EXPRESSIONS),"cast":cast}
    (ROOT/"preview"/"art.js").write_text("window.portraitArt = "+json.dumps(bundle,ensure_ascii=False,separators=(",",":"))+";\n",encoding="utf-8")
    if args.png:
        render_png(cast)
