"""Pure framing decisions, shared by analyzer and regression tests."""
import numpy as np

def clamp_box(x, y, w, h, *, width, height):
    W, H = width, height
    w, h = min(w, W), min(h, H)
    return dict(x=round(min(max(0, x), W - w), 1), y=round(min(max(0, y), H - h), 1), w=round(w, 1), h=round(h, 1))
def inter(a, b):  # area de intersecao entre (x0,y0,x1,y1)
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
def crop_window(boxes, others, aspect, face_frac, min_h, solo=False, *, width, height, overlays=(), warnings=None):
    """Janela de crop pro grupo `boxes` (regras de Pedro, 14/10/2026):
    - cabeca inteira (cabelo acima do rosto, queixo/pescoco), nunca so o rosto;
    - solo: rosto no centro (45-55%), sem cortar cabeca; evitar vizinho quando houver geometria;
    - painel (dividido): pessoa/grupo centrado, camera afastada mostrando peito e maos; do vizinho so evita a cabeca
      (15/10/2026: Pedro achou os paineis apertados e descentrados; quem esta perto da camera aparecia so a cabeca);
    - fora de selo/marca fixa (--avoid); se nao couber, aproxima ate 25% antes de aceitar o selo.
    Busca em grade e escolhe o menor custo."""
    W, H = width, height
    avisos = warnings if warnings is not None else []
    clampbox = lambda x, y, w, h: clamp_box(x, y, w, h, width=W, height=H)
    fw = max(b[2] for b in boxes); fh = max(b[3] for b in boxes)
    gcx = np.mean([b[0] + b[2] / 2 for b in boxes]); cy = np.mean([b[1] + b[3] / 2 for b in boxes])
    hb = (min(b[0] for b in boxes) - .3 * fw, min(b[1] for b in boxes) - .5 * fh, max(b[0] + b[2] for b in boxes) + .3 * fw,
          max(b[1] + b[3] for b in boxes) + (.35 if solo else 1.1) * fh)  # painel: ate o peito de quem esta mais perto
    target = 0.5
    zones = [(o[0] - .8 * o[2], o[1] - .5 * o[3], o[0] + 1.8 * o[2], H) if solo  # solo: cabeca, ombro e braco do vizinho fora
             else (o[0] - .2 * o[2], o[1] - .4 * o[3], o[0] + 1.2 * o[2], o[1] + 1.2 * o[3]) for o in others]  # painel: so a cabeca
    h0 = min(H, max(min_h, fh / face_frac, (hb[2] - hb[0]) * 1.15 / aspect))
    best = None
    for allow_overlay in (False, True):
        for zoom in (1, .95, .9, .85, .8, .75):
            h = min(H, max(min_h * .9, h0 * zoom)); w = h * aspect
            if w > W: w = W; h = w / aspect
            if w < hb[2] - hb[0] or h < hb[3] - hb[1]: continue
            y = min(max(0, min(cy - h * .42, hb[1])), H - h)
            if y + h < hb[3]: y = max(0, hb[3] - h)
            lo, hi = max(0, hb[2] - w), min(W - w, hb[0])
            if hi < lo: continue
            centered_x = min(max(gcx - w / 2, lo), hi)
            for x in sorted(set([float(centered_x)] + list(np.arange(lo, hi + 1, 6)))):
                if abs((gcx - x) / w - .5) > .05: continue
                r = (x, y, x + w, y + h)
                if not allow_overlay and any(inter(r, (ox, oy, ox + ow, oy + oh)) for ox, oy, ow, oh in overlays): continue
                cost = abs((gcx - x) / w - target) * 2 + sum(inter(r, z) for z in zones) / (w * h) * 8 + (1 - zoom) * .8
                if best is None or cost < best[0]: best = (cost, x, y, w, h)
        if best: break
    if best is None:
        # Source edges/group geometry can make centering impossible. Keep the head;
        # expose the limitation instead of silently calling this a centered crop.
        avisos.append('crop sem centro viavel (45-55%); revisar limite da fonte/grupo')
        return clampbox(gcx - h0 * aspect / 2, min(cy - h0 * .42, hb[1]), h0 * aspect, h0)
    _, x, y, w, h = best
    if any(inter((x, y, x + w, y + h), (ox, oy, ox + ow, oy + oh)) for ox, oy, ow, oh in overlays):
        avisos.append(f'janela em ({x:.0f},{y:.0f}) inclui selo fixo da fonte; sem desvio possivel sem cortar cabeca')
    return clampbox(x, y, w, h)

def assign_voices(score, seconds, min_margin=.1, min_score=.15):
    """Independent hypotheses: one person can have several fragmented voice IDs.

    Scores measure visibility/activity, not calibrated speaker probabilities.
    Ties abstain. Visual + audio review is still required for every person.
    """
    assign = {}
    for v, row in enumerate(score):
        if not len(row): continue
        p = int(np.argmax(row))
        runner_up = max((value for j, value in enumerate(row) if j != p), default=0)
        if row[p] > min_score and row[p] - runner_up >= min_margin:
            assign[v] = p
    return assign


def match_voices(E, V, min_sim=.45, min_margin=.08):
    """Speech-chunk voice prints x enrolled prints -> index of the enrolled person, -1 = undecided.

    Thresholds measured on episode 503 (16/11/2026): own voice 0.6-0.75, other people <= 0.43,
    two male guests 0.40 apart. Undecided is the safe side: the layout falls back to stack.
    """
    E, V = np.asarray(E, dtype=float), np.asarray(V, dtype=float)
    if not len(E) or not len(V): return np.full(len(E), -1)
    sim = E @ V.T
    best, top = sim.argmax(1), sim.max(1)
    second = np.sort(sim, 1)[:, -2] if len(V) > 1 else np.full(len(E), -1.0)
    return np.where((top >= min_sim) & (top - second >= min_margin), best, -1)


def merge_short(plan, min_seg):
    """Short turns become their own stack, widened to min_seg at the neighbour's expense.

    Never borrow the other speaker's solo, and never turn a long solo into stack because of a
    one-second aside (16/11/2026: 30 s solo + 1 s interjection came out as 31 s of stack).
    """
    merged = []
    for original in plan:
        p = original[:]
        prev = merged[-1] if merged else None
        if prev and prev[2] == p[2]:
            prev[1] = p[1]
        elif prev and p[1] - p[0] < min_seg:
            start = p[1] - min_seg
            if prev[2] == 'stack' or start - prev[0] < min_seg:  # what is left of prev would be short too
                prev[1] = p[1]; prev[2] = 'stack'
            else:
                prev[1] = start; merged.append([start, p[1], 'stack'])
        else:
            merged.append(p)
    if len(merged) > 1 and merged[0][1] - merged[0][0] < min_seg:
        first, nxt = merged[0], merged[1]
        end = first[0] + min_seg
        if nxt[2] == 'stack' or nxt[1] - end < min_seg:
            nxt[0] = first[0]; nxt[2] = 'stack'; merged.pop(0)
        else:
            first[1] = nxt[0] = end; first[2] = 'stack'
    out = []
    for p in merged:  # the rules above can leave two stacks side by side
        if out and out[-1][2] == p[2]: out[-1][1] = p[1]
        else: out.append(p)
    return out
