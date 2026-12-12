"""MeshForge Studio Blender add-on. SPDX-License-Identifier: GPL-3.0-or-later."""
bl_info = {
    'name': 'MeshForge Studio', 'author': 'raesktv-creator',
    'version': (0, 2, 0), 'blender': (4, 2, 0),
    'location': 'View3D > Sidebar > MeshForge',
    'description': 'Mesh diagnostics, repair copies, UV packing and curve hair cards',
    'category': 'Mesh',
}
import bpy
import json
from .core import audit
from .tools import classes as tool_classes, MeshForgeSettings


class MESHFORGE_OT_audit(bpy.types.Operator):
    bl_idname = 'meshforge.audit'
    bl_label = 'Audit Selected Meshes'
    bl_description = 'Inspect base meshes and copy a JSON diagnostic report to the clipboard'

    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT' and any(o.type == 'MESH' for o in context.selected_objects)

    def execute(self, context):
        results = []
        for obj in context.selected_objects:
            if obj.type != 'MESH':
                continue
            mesh = obj.data
            uv = mesh.uv_layers.active
            uv_faces = None if uv is None else [[tuple(uv.data[i].uv) for i in p.loop_indices] for p in mesh.polygons]
            stats = audit(list(mesh.vertices), [tuple(e.vertices) for e in mesh.edges],
                          [list(p.vertices) for p in mesh.polygons], [p.area for p in mesh.polygons], uv_faces)
            results.append({'object': obj.name, 'uv_layer': uv.name if uv else None, **stats})
        report = json.dumps({'version': '0.2.0', 'objects': results}, indent=2)
        context.window_manager.clipboard = report
        text = bpy.data.texts.new('MeshForge Audit.json')
        text.write(report)
        self.report({'INFO'}, f'Audited {len(results)} mesh(es). Report copied to clipboard and saved as a Blender text block.')
        return {'FINISHED'}


class MESHFORGE_PT_panel(bpy.types.Panel):
    bl_label = 'MeshForge Studio'
    bl_idname = 'MESHFORGE_PT_panel'
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'MeshForge'

    def draw(self, context):
        layout = self.layout
        layout.label(text='MeshForge | v0.2.0')
        layout.operator('meshforge.audit', icon='VIEWZOOM')
        layout.label(text='Object Mode · Select meshes')
        layout.label(text='Results: Text Editor / clipboard')
        cfg = context.scene.meshforge_settings
        box = layout.box()
        box.label(text='Geometry Repair (copies)')
        box.prop(cfg, 'loose')
        box.prop(cfg, 'merge')
        if cfg.merge:
            box.prop(cfg, 'distance')
        box.prop(cfg, 'normals')
        box.operator('meshforge.repair')
        box = layout.box()
        box.label(text='UV Layout (new map)')
        box.prop(cfg, 'margin')
        box.operator('meshforge.pack_uv')
        box = layout.box()
        box.label(text='Hair Cards (select curves)')
        box.prop(cfg, 'width')
        box.prop(cfg, 'taper')
        box.prop(cfg, 'samples')
        box.operator('meshforge.hair')


classes = tool_classes + (MESHFORGE_OT_audit, MESHFORGE_PT_panel)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.meshforge_settings = bpy.props.PointerProperty(type=MeshForgeSettings)


def unregister():
    del bpy.types.Scene.meshforge_settings
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
