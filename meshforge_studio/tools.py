"""Blender operators. SPDX-License-Identifier: GPL-3.0-or-later."""
import bpy
import bmesh
from mathutils.geometry import interpolate_bezier
from bpy.props import BoolProperty, FloatProperty, IntProperty
from .geometry import pack_uv_grid, hair_ribbon


def meshes(context):
    return [obj for obj in context.selected_objects if obj.type=='MESH']


class MeshForgeSettings(bpy.types.PropertyGroup):
    merge: BoolProperty(name="Merge by Distance", default=False)
    distance: FloatProperty(name="Merge Distance", default=0.0001, min=0.000001, precision=6)
    loose: BoolProperty(name="Remove Loose Geometry", default=True)
    normals: BoolProperty(name="Recalculate Normals", default=False)
    margin: FloatProperty(name="Cell Padding", default=0.04, min=0.0, max=0.45, subtype='FACTOR')
    width: FloatProperty(name="Card Width", default=0.05, min=0.0001, subtype='DISTANCE')
    taper: FloatProperty(name="Tip Width Ratio", default=0.25, min=0.01, max=1.0)
    samples: IntProperty(name="Bezier Samples per Segment", default=8, min=2, max=64)


class MESHFORGE_OT_repair(bpy.types.Operator):
    bl_idname = 'meshforge.repair'
    bl_label = 'Repair Copies'
    bl_description = 'Duplicate base meshes and clean the copies; originals are unchanged'
    bl_options = {'REGISTER','UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode=='OBJECT' and bool(meshes(context))

    def execute(self, context):
        cfg=context.scene.meshforge_settings
        count=0
        for src in meshes(context):
            if src.data.shape_keys:
                self.report({'WARNING'},f'Skipped {src.name}: shape keys')
                continue
            data=src.data.copy()
            bm=bmesh.new()
            try:
                bm.from_mesh(data)
                if cfg.merge:
                    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=cfg.distance)
                if cfg.loose:
                    bmesh.ops.delete(bm,geom=[e for e in bm.edges if not e.link_faces],context='EDGES')
                    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_edges and not v.link_faces],context='VERTS')
                if cfg.normals:
                    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
                bm.to_mesh(data)
                data.update()
            except Exception as exc:
                bpy.data.meshes.remove(data)
                self.report({'WARNING'},f'{src.name}: {exc}')
                continue
            finally:
                bm.free()
            obj=src.copy()
            obj.data=data
            obj.name=src.name+'_MF_Repair'
            context.collection.objects.link(obj)
            obj.select_set(False)
            count+=1
        self.report({'INFO'},f'Created {count} repair copies')
        return {'FINISHED'} if count else {'CANCELLED'}


class MESHFORGE_OT_pack_uv(bpy.types.Operator):
    bl_idname = 'meshforge.pack_uv'
    bl_label = 'Pack UVs to New Map'
    bl_description = 'Grid-pack active UV islands into a new layer without replacing the original'
    bl_options = {'REGISTER','UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode=='OBJECT' and bool(meshes(context))

    def execute(self, context):
        count=0
        for obj in meshes(context):
            mesh=obj.data
            if mesh.users>1 or mesh.library or not mesh.uv_layers.active or not mesh.polygons:
                self.report({'WARNING'},f'Skipped {obj.name}: needs editable single-user mesh and UVs')
                continue
            old=mesh.uv_layers.active
            old_name=old.name
            faces=[list(p.vertices) for p in mesh.polygons]
            uv=[[tuple(old.data[i].uv) for i in p.loop_indices] for p in mesh.polygons]
            try:
                packed=pack_uv_grid(faces,uv,context.scene.meshforge_settings.margin)
                layer=mesh.uv_layers.new(name='MF_Packed',do_init=True)
                if layer is None:
                    raise ValueError('Cannot create another UV layer')
                for p,coords in zip(mesh.polygons,packed):
                    for i,coord in zip(p.loop_indices,coords):
                        layer.data[i].uv=coord
                mesh.uv_layers.active_index=mesh.uv_layers.find(layer.name)
                mesh.update()
                count+=1
            except Exception as exc:
                self.report({'WARNING'},f'{obj.name} ({old_name}): {exc}')
        self.report({'INFO'},f'Packed {count} mesh(es) to new UV layers')
        return {'FINISHED'} if count else {'CANCELLED'}


def spline_points(obj,spline,samples):
    if spline.use_cyclic_u:
        raise ValueError('Closed splines are not supported')
    if spline.type=='POLY':
        return [tuple(obj.matrix_world @ p.co.to_3d()) for p in spline.points]
    if spline.type=='BEZIER':
        out=[]
        for a,b in zip(spline.bezier_points,list(spline.bezier_points)[1:]):
            segment=interpolate_bezier(a.co,a.handle_right,b.handle_left,b.co,samples+1)
            out.extend(segment if not out else segment[1:])
        return [tuple(obj.matrix_world @ p) for p in out]
    raise ValueError('Only open Poly and Bezier splines are supported')


class MESHFORGE_OT_hair(bpy.types.Operator):
    bl_idname='meshforge.hair'
    bl_label='Generate Hair Cards'
    bl_description='Create tapered quad ribbons with UVs along selected legacy curve splines'
    bl_options={'REGISTER','UNDO'}

    @classmethod
    def poll(cls,context):
        return context.mode=='OBJECT' and any(o.type=='CURVE' for o in context.selected_objects)

    def execute(self,context):
        cfg=context.scene.meshforge_settings
        count=0
        for obj in list(context.selected_objects):
            if obj.type!='CURVE':
                continue
            for i,spline in enumerate(obj.data.splines):
                try:
                    verts,faces,uv=hair_ribbon(spline_points(obj,spline,cfg.samples),cfg.width,cfg.taper)
                except ValueError as exc:
                    self.report({'WARNING'},f'{obj.name}: {exc}')
                    continue
                name=f'{obj.name}_MF_Card_{i+1:02d}'
                data=bpy.data.meshes.new(name)
                data.from_pydata(verts,[],faces)
                data.update()
                layer=data.uv_layers.new(name='UVMap')
                for p in data.polygons:
                    for li in p.loop_indices:
                        layer.data[li].uv=uv[data.loops[li].vertex_index]
                card=bpy.data.objects.new(name,data)
                context.collection.objects.link(card)
                count+=1
        self.report({'INFO'},f'Generated {count} hair card(s)')
        return {'FINISHED'} if count else {'CANCELLED'}


classes=(MeshForgeSettings,MESHFORGE_OT_repair,MESHFORGE_OT_pack_uv,MESHFORGE_OT_hair)
