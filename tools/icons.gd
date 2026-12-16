# Run with Godot --headless --path . --script tools/icons.gd
extends SceneTree

const PAINT = """
<defs>
<linearGradient id="sky" x2="0" y2="1">
 <stop stop-color="#02d9f9"/><stop offset="0.58" stop-color="#008df6"/><stop offset="1" stop-color="#1643b0"/>
</linearGradient>
<linearGradient id="gold" x2="0.17" y2="1">
 <stop stop-color="#fff189"/><stop offset="0.3" stop-color="#ffce1d"/><stop offset=".7" stop-color="#ff9a06"/><stop offset="1" stop-color="#e74302"/>
</linearGradient>
<linearGradient id="glass" x2=".22" y2="1">
 <stop stop-color="#26c3f5"/><stop offset="1" stop-color="#e1fcff"/>
</linearGradient>
<linearGradient id="rim" x2="0" y2="1">
 <stop stop-color="white"/><stop offset="1" stop-color="#8ec6e9"/>
</linearGradient>
<linearGradient id="tire" x2=".2" y2="1">
 <stop stop-color="#455687"/><stop offset="1" stop-color="#0b163f"/>
</linearGradient>
</defs>
"""

const SKY = """
<rect width="512" height="512" fill="url(#sky)"/>
<path fill="#ffffff" fill-opacity=".12" d="M253 275L0 130V40Z M253 275L70 0H170Z M253 275L243 0H312Z M253 275L448 0H512V33Z M253 275L512 142V212Z M253 275L512 305V404Z M253 275L0 378V264Z"/>
"""
const SHADOW = '<ellipse cx="249" cy="404" rx="211" ry="38" fill="#133799" opacity=".55"/>'

const CAR = """
<g transform="rotate(-7 256 260)">
<!-- Far side wheel and rear tyre -->
<ellipse cx="344" cy="365" rx="54" ry="61" fill="#101b3b"/>
<path d="M74 258C42 257 30 277 32 319S60 396 99 396L130 389V265Z" fill="#122141"/>
<ellipse cx="75" cy="329" rx="42" ry="62" fill="url(#tire)" stroke="#101c47" stroke-width="9"/>
<ellipse cx="77" cy="330" rx="26" ry="43" fill="url(#rim)"/>
<ellipse cx="80" cy="330" rx="14" ry="25" fill="#4271a2"/>
<ellipse cx="79" cy="328" rx="8" ry="15" fill="#ffb816"/>
<!-- Rounded cabin and bonnet -->
<path d="M49 260 Q38 207 72 188L114 126Q141 88 209 87L284 89Q340 90 367 134L406 209Q473 223 478 278L479 331Q475 381 411 387L232 379Q211 372 207 328Q187 267 154 288L120 332Q106 250 70 260Z" fill="url(#gold)" stroke="#a43909" stroke-width="9" stroke-linejoin="round"/>
<path d="M108 153Q125 97 202 96H271Q326 99 342 118Q191 93 164 161Z" fill="#fff49c"/>
<path d="M80 208L121 147Q136 126 165 123L143 216Z" fill="#21669d" stroke="#a64510" stroke-width="7" stroke-linejoin="round"/>
<path d="M98 202L133 148L146 140L124 208Z" fill="#67ddfd"/>
<path d="M173 211L191 146Q197 122 232 120H296Q337 121 351 149L389 214Q280 204 173 229Z" fill="url(#glass)" stroke="#ae4e0a" stroke-width="9" stroke-linejoin="round"/>
<path d="M186 211L201 151Q207 130 236 130H260L210 211Z" fill="#f3feff" opacity=".7"/>
<path d="M328 141L361 200H345L311 138Z" fill="#dcffff" opacity=".6"/>
<!-- Friendly eyes -->
<ellipse cx="253" cy="181" rx="15" ry="23" fill="#142653"/>
<ellipse cx="328" cy="180" rx="14" ry="22" fill="#142653"/>
<circle cx="248" cy="174" r="6" fill="white"/><circle cx="324" cy="173" r="6" fill="white"/>
<path d="M141 237Q218 205 354 211Q439 215 459 256Q416 241 307 252L205 265Z" fill="#ffdc2f"/>
<path d="M287 216L318 215Q366 224 385 246L350 248Q330 224 287 216Z" fill="white"/>
<path d="M330 215L343 215Q388 218 407 245L394 245Q374 222 330 215Z" fill="white"/>
<path d="M73 221Q98 205 149 231L147 273Q111 238 74 246Z" fill="#fffce1"/>
<path d="M111 221Q101 182 130 179Q165 178 172 217L159 228Z" fill="#f43f12" stroke="#ba380d" stroke-width="6"/>
<path d="M117 202Q113 184 140 186L150 194Q124 193 117 202Z" fill="#ffae52"/>
<!-- Headlights and bumper -->
<ellipse cx="281" cy="292" rx="39" ry="40" fill="#ffed68"/>
<ellipse cx="280" cy="296" rx="35" ry="36" fill="#b85610"/>
<circle cx="282" cy="295" r="28" fill="#c6f7ff"/>
<circle cx="287" cy="288" r="21" fill="white"/>
<ellipse cx="441" cy="281" rx="26" ry="35" fill="#b85610"/>
<ellipse cx="444" cy="280" rx="21" ry="28" fill="#ddfcff"/>
<ellipse cx="447" cy="275" rx="15" ry="19" fill="white"/>
<path d="M244 355Q351 379 464 341" fill="none" stroke="#b8420b" stroke-width="21" stroke-linecap="round"/>
<path d="M245 351Q349 372 464 337" fill="none" stroke="url(#rim)" stroke-width="15" stroke-linecap="round"/>
<path d="M328 299Q370 314 408 290Q404 333 372 335Q342 339 328 299Z" fill="#3c2036" stroke="#823211" stroke-width="4" stroke-linejoin="round"/>
<path d="M350 327Q367 311 388 323Q371 342 350 327Z" fill="#ff6470"/>
<!-- Front tyre -->
<path d="M116 343Q111 249 175 247Q230 241 245 349L230 373L120 368Z" fill="#b94a0a"/>
<path d="M145 271C102 282 111 403 162 421Q231 444 244 378Q258 305 201 276Q175 265 145 271Z" fill="#111d43"/>
<ellipse cx="164" cy="347" rx="54" ry="76" fill="url(#tire)" stroke="#111e46" stroke-width="8"/>
<ellipse cx="165" cy="345" rx="37" ry="53" fill="url(#rim)"/>
<ellipse cx="166" cy="345" rx="26" ry="37" fill="#356198"/>
<ellipse cx="161" cy="344" rx="18" ry="26" fill="url(#gold)"/>
<ellipse cx="158" cy="338" rx="9" ry="13" fill="#fff084"/>
</g>
<path d="M400 48Q402 89 440 92Q405 96 400 135Q395 98 363 92Q398 86 400 48Z" fill="#fff9af"/>
<path d="M79 121Q82 146 105 149Q83 151 79 175Q74 153 53 149Q76 142 79 121Z" fill="white"/>
"""

const MONO = """
<path fill="white" fill-rule="evenodd" d="M43 248Q49 220 78 208L122 125Q139 92 184 92H328Q375 92 391 125L434 208Q469 220 469 257V350Q469 370 449 370H436V399Q436 423 410 423H371Q345 423 345 399V370H167V399Q167 423 141 423H102Q76 423 76 399V370H63Q43 370 43 350Z M136 207H377L346 146Q341 136 322 136H190Q171 136 165 146Z M99 282a33 33 0 1 0 66 0a33 33 0 1 0-66 0 M347 282a33 33 0 1 0 66 0a33 33 0 1 0-66 0 M201 282Q255 315 311 282Q255 382 201 282Z"/>
"""

func render(file, size, layers):
    var svg = '<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">'+PAINT+layers+"</svg>"
    var image = Image.new()
    if image.load_svg_from_string(svg,3.0) != OK:
        push_error("Could not render "+file)
        return false
    image.resize(size,size,Image.INTERPOLATE_LANCZOS)
    return image.save_png("res://Art/"+file+".png") == OK

func _initialize():
    var inset = '<g transform="translate(107.52 107.52) scale(.58)">'
    var ok = render("launcher",512,SKY+SHADOW+CAR)
    ok = render("foreground",432,inset+SHADOW+CAR+"</g>") and ok
    ok = render("background",432,SKY) and ok
    ok = render("mono",432,inset+MONO+"</g>") and ok
    ok = render("splash",384,CAR) and ok
    quit(0 if ok else 1)
