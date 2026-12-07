"""Builds the tabletop case for the board behind a 7-inch display in Fusion 360 from case_plan.json,
in this script's folder.

In Fusion: Utilities > Add-Ins > Scripts and Add-Ins, the "+" beside My Scripts, pick this
folder, then Run. It opens a new design, in mm, with these components:
  Front            the front plate and the walls round the display, printed plate down
  Back             the back panel and the walls round the board, with the fan in its left wall,
                   printed outside down
  Stands           two, one under each end of the bottom wall; printed on their sides
  Board reference  the board and its taller parts, the Pico, the fan, the display, the flat cable
                   and the table, to check the fit; not for printing
Every body is placed as it is when assembled, the display's face up and the table under the
stands. To print one, right-click it and Save As Mesh (or Utilities > 3D Print), and lay it flat
in the slicer.

case_plan.json comes from ../make_case.py with ../case_settings_7in_tabletop.json: run that again
after the board changes, then run this script again. The script is ../CS_int_v2_Case_7in's with two
more shapes: a cylinder along x (the fan's screw holes in the left wall) and a prism, a convex
outline in y and z from one x to another (the stands, the window through each, and the table).
"""
import json
import math
import os
import traceback

import adsk.core
import adsk.fusion

CM = 0.1  # the plan is in mm, Fusion's API in cm
BIG = 1000.0  # mm: the size of the slabs a frustum is cut from


def point(x, y, z):
    return adsk.core.Point3D.create(x * CM, y * CM, z * CM)


def unit(x, y, z):
    n = math.sqrt(x * x + y * y + z * z)
    return adsk.core.Vector3D.create(x / n, y / n, z / n)


class Builder:
    def __init__(self):
        self.tb = adsk.fusion.TemporaryBRepManager.get()
        self.failed = []

    def box(self, x0, y0, z0, x1, y1, z1, angle=0.0, cx=None, cy=None):
        if angle:
            a = math.radians(angle)
            along = adsk.core.Vector3D.create(math.cos(a), math.sin(a), 0)
            across = adsk.core.Vector3D.create(-math.sin(a), math.cos(a), 0)
        else:
            along = adsk.core.Vector3D.create(1, 0, 0)
            across = adsk.core.Vector3D.create(0, 1, 0)
        cx = (x0 + x1) / 2 if cx is None else cx
        cy = (y0 + y1) / 2 if cy is None else cy
        obb = adsk.core.OrientedBoundingBox3D.create(point(cx, cy, (z0 + z1) / 2), along, across,
                                                     abs(x1 - x0) * CM, abs(y1 - y0) * CM, abs(z1 - z0) * CM)
        return self.tb.createBox(obb)

    def slab(self, mid, along, across, inward):
        """Everything on the inward side of the plane through mid that holds along and across."""
        c = point(mid[0] + inward[0] * BIG / 2, mid[1] + inward[1] * BIG / 2, mid[2] + inward[2] * BIG / 2)
        obb = adsk.core.OrientedBoundingBox3D.create(c, unit(*along), unit(*across), BIG * CM, BIG * CM, BIG * CM)
        return self.tb.createBox(obb)

    def cylinder(self, x, y, d, z0, z1):
        r = d / 2 * CM
        return self.tb.createCylinderOrCone(point(x, y, z0), r, point(x, y, z1), r)

    def combine(self, target, tool, kind, what):
        if not self.tb.booleanOperation(target, tool, kind):
            self.failed.append(what)

    def shape(self, s):
        t = s['type']
        if t == 'box':
            return self.box(s['x0'], s['y0'], s['z0'], s['x1'], s['y1'], s['z1'])
        if t == 'cyl':
            return self.cylinder(s['x'], s['y'], s['d'], s['z0'], s['z1'])
        if t == 'cone':
            return self.tb.createCylinderOrCone(point(s['x'], s['y'], s['z0']), max(s['d0'], 0.02) / 2 * CM,
                                                point(s['x'], s['y'], s['z1']), max(s['d1'], 0.02) / 2 * CM)
        if t == 'rbox':
            r = min(s['r'], (s['x1'] - s['x0']) / 2 - 0.01, (s['y1'] - s['y0']) / 2 - 0.01)
            if r <= 0.01:
                return self.box(s['x0'], s['y0'], s['z0'], s['x1'], s['y1'], s['z1'])
            body = self.box(s['x0'] + r, s['y0'], s['z0'], s['x1'] - r, s['y1'], s['z1'])
            self.combine(body, self.box(s['x0'], s['y0'] + r, s['z0'], s['x1'], s['y1'] - r, s['z1']),
                         adsk.fusion.BooleanTypes.UnionBooleanType, 'rounded box')
            for x in (s['x0'] + r, s['x1'] - r):
                for y in (s['y0'] + r, s['y1'] - r):
                    self.combine(body, self.cylinder(x, y, 2 * r, s['z0'], s['z1']),
                                 adsk.fusion.BooleanTypes.UnionBooleanType, 'rounded box corner')
            return body
        if t == 'hex':  # three slabs, each a pair of flats, 60 degrees apart
            af, x, y = s['af'], s['x'], s['y']
            body = None
            for k in range(3):
                a = s.get('angle', 0.0) + 60 * k
                slab = self.box(x - af, y - af / 2, s['z0'], x + af, y + af / 2, s['z1'], a, x, y)
                if body is None:
                    body = slab
                else:
                    self.combine(body, slab, adsk.fusion.BooleanTypes.IntersectionBooleanType, 'hexagon')
            return body
        if t == 'frustum':  # a box as big as its far end, cut down by four sloping planes
            g, h = s['grow'], s['z1'] - s['z0']
            x0, y0, x1, y1, zm = s['x0'], s['y0'], s['x1'], s['y1'], (s['z0'] + s['z1']) / 2
            e = max(g, 0.0)
            body = self.box(x0 - e, y0 - e, s['z0'], x1 + e, y1 + e, s['z1'])
            ym, xm = (y0 + y1) / 2, (x0 + x1) / 2
            for mid, along, across, inward in (
                    ((x0 - g / 2, ym, zm), (-g, 0, h), (0, 1, 0), (h, 0, g)),
                    ((x1 + g / 2, ym, zm), (g, 0, h), (0, 1, 0), (-h, 0, g)),
                    ((xm, y0 - g / 2, zm), (0, -g, h), (1, 0, 0), (0, h, g)),
                    ((xm, y1 + g / 2, zm), (0, g, h), (1, 0, 0), (0, -h, g))):
                n = math.sqrt(sum(v * v for v in inward))
                self.combine(body, self.slab(mid, along, across, tuple(v / n for v in inward)),
                             adsk.fusion.BooleanTypes.IntersectionBooleanType, 'frustum side')
            return body
        if t == 'cylx':  # a cylinder along x
            r = s['d'] / 2 * CM
            return self.tb.createCylinderOrCone(point(s['x0'], s['y'], s['z']), r, point(s['x1'], s['y'], s['z']), r)
        if t == 'prism':  # a convex outline in y and z, from x0 to x1: a box cut down by a plane at each edge
            pts = s['pts']
            ys, zs = [p[0] for p in pts], [p[1] for p in pts]
            body = self.box(s['x0'], min(ys), min(zs), s['x1'], max(ys), max(zs))
            cy, cz, xm = sum(ys) / len(ys), sum(zs) / len(zs), (s['x0'] + s['x1']) / 2
            for k in range(len(pts)):
                (ya, za), (yb, zb) = pts[k], pts[(k + 1) % len(pts)]
                ny, nz = -(zb - za), yb - ya
                if ny * (cy - ya) + nz * (cz - za) < 0:
                    ny, nz = -ny, -nz
                n = math.hypot(ny, nz)
                self.combine(body, self.slab((xm, (ya + yb) / 2, (za + zb) / 2), (0, yb - ya, zb - za), (1, 0, 0),
                                             (0, ny / n, nz / n)),
                             adsk.fusion.BooleanTypes.IntersectionBooleanType, 'prism side')
            return body
        raise ValueError('unknown shape ' + t)

    def body(self, spec, progress):
        target = self.shape(spec['start'])
        for i, op in enumerate(spec['ops']):
            kind = (adsk.fusion.BooleanTypes.DifferenceBooleanType if op['op'] == 'cut'
                    else adsk.fusion.BooleanTypes.UnionBooleanType)
            try:
                tool = self.shape(op['shape'])
            except Exception:
                self.failed.append('%s: %s %d (%s) could not be made' % (spec['name'], op['op'], i, op['shape']['type']))
                continue
            self.combine(target, tool, kind, '%s: %s %d (%s)' % (spec['name'], op['op'], i, op['shape']['type']))
            progress()
        return target


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, 'case_plan.json'), encoding='utf-8') as fh:
            plan = json.load(fh)

        app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.DirectDesignType
        design.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
        root = design.rootComponent

        total = sum(len(b['ops']) for b in plan['bodies']) + len(plan['reference'])
        dlg = ui.createProgressDialog()
        dlg.isCancelButtonShown = False
        dlg.show(plan['title'], 'Building: %v of %m shapes', 0, total, 0)
        done = [0]

        def progress():
            done[0] += 1
            if done[0] % 5 == 0:
                dlg.progressValue = done[0]
                adsk.doEvents()

        builder = Builder()
        comps = {}

        def component(name):
            if name not in comps:
                occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
                occ.component.name = name
                comps[name] = occ
            return comps[name].component

        for spec in plan['bodies']:
            comp = component(spec.get('component') or ('Plungers' if spec['name'].startswith('Plunger') else spec['name']))
            body = comp.bRepBodies.add(builder.body(spec, progress))
            body.name = spec['name']

        ref = component('Board reference')
        for item in plan['reference']:
            body = ref.bRepBodies.add(builder.shape(item['shape']))
            body.name = item['name']
            body.opacity = 0.35
            progress()
        dlg.hide()
        app.activeViewport.fit()

        text = '%s: %d bodies built from %s (%s).\n\n%s' % (
            plan['title'], len(plan['bodies']), plan['board'], plan['made'], '\n'.join(plan['report']))
        if plan.get('problems'):
            text += '\n\nThe plan has problems:\n' + '\n'.join(plan['problems'])
        if builder.failed:
            text += '\n\nThese steps failed:\n' + '\n'.join(builder.failed[:20])
        text += ('\n\nThe bodies are placed as assembled, the display\'s face up. To print one, right-click it and '
                 'Save As Mesh, and lay it flat in the slicer: the Front plate down, the Back outside down, the stands on '
                 'their sides.')
        ui.messageBox(text, plan['title'])
    except Exception:
        if ui:
            ui.messageBox('Failed:\n{}'.format(traceback.format_exc()))
