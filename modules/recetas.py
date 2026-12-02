# ---------------------------------------------------------
    # 2. CREAR NUEVA RECETA
    # ---------------------------------------------------------
    with tab_nueva:
        st.subheader("➕ Diseñar Receta")

        res_ins = supabase.table("insumos").select("*").order("nombre").execute()
        insumos = res_ins.data or []

        if not insumos:
            st.warning("⚠️ Debes cargar insumos en el inventario antes de armar recetas.")
            return

        insumos_comestibles = {
            i["nombre"]: i for i in insumos if i.get("rubro") != NOMBRE_RUBRO_PACKAGING
        }
        insumos_packaging = {
            i["nombre"]: i for i in insumos if i.get("rubro") == NOMBRE_RUBRO_PACKAGING
        }

        if "borrador_ingredientes" not in st.session_state:
            st.session_state.borrador_ingredientes = []
        if "borrador_packaging" not in st.session_state:
            st.session_state.borrador_packaging = []
        if "edit_borrador_ing_idx" not in st.session_state:
            st.session_state.edit_borrador_ing_idx = None
        if "edit_borrador_pkg_idx" not in st.session_state:
            st.session_state.edit_borrador_pkg_idx = None

        c1, c2, c3 = st.columns([3, 1, 1])
        r_nombre = c1.text_input("Nombre de la Receta / Producto *", placeholder="Ej. Torta Pasta Frola", key="new_r_nombre")
        r_rendimiento = c2.number_input("Porciones / Rendimiento por Lote", min_value=1, value=1, key="new_r_rend")
        r_tiempo = c3.number_input("Tiempo (Mins)", min_value=0, value=45, key="new_r_tiempo")
        r_desc = st.text_area("Descripción / Preparación", placeholder="Notas del chef...", key="new_r_desc")

        st.markdown("---")

        # --- BLOQUE 1: INGREDIENTES COMESTIBLES ---
        st.markdown("#### 🥣 1. Ingredientes de la Preparación")
        if insumos_comestibles:
            col_i1, col_i2, col_i3 = st.columns([4, 2, 2])
            ins_sel_nombre = col_i1.selectbox(
                "Seleccionar Ingrediente Comestible",
                options=list(insumos_comestibles.keys()),
                key="sb_ingredientes"
            )
            ins_obj = insumos_comestibles[ins_sel_nombre]

            cant_ingrediente = col_i2.number_input(
                f"Cantidad ({ins_obj['unidad_medida']})",
                min_value=0.01,
                step=1.0,
                format="%.2f",
                key="cant_ing"
            )

            if col_i3.button("➕ Añadir Ingrediente", use_container_width=True, key="btn_add_ing"):
                costo_u = float(ins_obj["costo_unidad"] or 0)
                st.session_state.borrador_ingredientes.append({
                    "insumo_id": ins_obj["id"],
                    "nombre": ins_obj["nombre"],
                    "rubro": ins_obj.get("rubro", "Sin Rubro"),
                    "cantidad": cant_ingrediente,
                    "unidad": ins_obj["unidad_medida"],
                    "costo_u": costo_u,
                    "subtotal": cant_ingrediente * costo_u
                })
                st.rerun()
        else:
            st.info("No tienes insumos comestibles registrados aún.")

        if st.session_state.borrador_ingredientes:
            st.caption("Ingredientes añadidos:")
            h1, h2, h3, h4, h5, h6, h7 = st.columns([3, 2, 2, 1.5, 1.5, 0.8, 0.8])
            h1.markdown("**Ingrediente**")
            h2.markdown("**Rubro**")
            h3.markdown("**Cantidad**")
            h4.markdown("**Costo U.**")
            h5.markdown("**Subtotal**")
            h6.markdown("**Editar**")
            h7.markdown("**Quitar**")

            indice_a_eliminar_ing = None
            for idx, item in enumerate(st.session_state.borrador_ingredientes):
                f1, f2, f3, f4, f5, f6, f7 = st.columns([3, 2, 2, 1.5, 1.5, 0.8, 0.8])
                f1.write(item["nombre"])
                f2.write(item["rubro"])
                f3.write(f"{item['cantidad']} {item['unidad']}")
                f4.write(f"${item['costo_u']:,.2f}")
                f5.write(f"${item['subtotal']:,.2f}")

                if f6.button("✏️", key=f"edit_ing_{idx}", help="Editar ingrediente"):
                    st.session_state.edit_borrador_ing_idx = idx
                    st.rerun()

                if f7.button("🗑️", key=f"del_ing_{idx}", help="Eliminar ingrediente"):
                    indice_a_eliminar_ing = idx

                # Panel de edición inline para la fila seleccionada
                if st.session_state.edit_borrador_ing_idx == idx and insumos_comestibles:
                    with st.container(border=True):
                        st.markdown(f"**Editando fila #{idx + 1}:** {item['nombre']}")
                        opciones_ing = list(insumos_comestibles.keys())
                        idx_default_ing = opciones_ing.index(item["nombre"]) if item["nombre"] in opciones_ing else 0

                        ec1, ec2, ec3, ec4 = st.columns([3, 2, 1.5, 1.5])
                        nuevo_nombre_ing = ec1.selectbox(
                            "Ingrediente",
                            options=opciones_ing,
                            index=idx_default_ing,
                            key=f"edit_ing_sel_{idx}"
                        )
                        nuevo_ins_obj = insumos_comestibles[nuevo_nombre_ing]
                        nueva_cant_ing = ec2.number_input(
                            f"Cantidad ({nuevo_ins_obj['unidad_medida']})",
                            min_value=0.01,
                            step=1.0,
                            format="%.2f",
                            value=float(item["cantidad"]),
                            key=f"edit_ing_cant_{idx}"
                        )

                        if ec3.button("💾 Aplicar", key=f"apply_edit_ing_{idx}", use_container_width=True):
                            nuevo_costo_u = float(nuevo_ins_obj["costo_unidad"] or 0)
                            st.session_state.borrador_ingredientes[idx] = {
                                "insumo_id": nuevo_ins_obj["id"],
                                "nombre": nuevo_ins_obj["nombre"],
                                "rubro": nuevo_ins_obj.get("rubro", "Sin Rubro"),
                                "cantidad": nueva_cant_ing,
                                "unidad": nuevo_ins_obj["unidad_medida"],
                                "costo_u": nuevo_costo_u,
                                "subtotal": nueva_cant_ing * nuevo_costo_u
                            }
                            st.session_state.edit_borrador_ing_idx = None
                            st.rerun()

                        if ec4.button("✖️ Cancelar", key=f"cancel_edit_ing_{idx}", use_container_width=True):
                            st.session_state.edit_borrador_ing_idx = None
                            st.rerun()

            if indice_a_eliminar_ing is not None:
                st.session_state.borrador_ingredientes.pop(indice_a_eliminar_ing)
                st.session_state.edit_borrador_ing_idx = None
                st.rerun()

        st.markdown("---")

        # --- BLOQUE 2: PACKAGING Y EMPAQUE ---
        st.markdown("#### 📦 2. Packaging y Presentación")
        if insumos_packaging:
            col_p1, col_p2, col_p3 = st.columns([4, 2, 2])
            pkg_sel_nombre = col_p1.selectbox(
                "Seleccionar Elemento de Packaging",
                options=list(insumos_packaging.keys()),
                key="sb_packaging"
            )
            pkg_obj = insumos_packaging[pkg_sel_nombre]

            cant_pkg = col_p2.number_input(
                f"Cantidad ({pkg_obj['unidad_medida']})",
                min_value=0.01,
                step=1.0,
                format="%.2f",
                key="cant_pkg"
            )

            if col_p3.button("➕ Añadir Packaging", use_container_width=True, key="btn_add_pkg"):
                costo_u = float(pkg_obj["costo_unidad"] or 0)
                st.session_state.borrador_packaging.append({
                    "insumo_id": pkg_obj["id"],
                    "nombre": pkg_obj["nombre"],
                    "rubro": NOMBRE_RUBRO_PACKAGING,
                    "cantidad": cant_pkg,
                    "unidad": pkg_obj["unidad_medida"],
                    "costo_u": costo_u,
                    "subtotal": cant_pkg * costo_u
                })
                st.rerun()
        else:
            st.info("No tienes insumos asignados al rubro 'Empaque y Descartables'.")

        if st.session_state.borrador_packaging:
            st.caption("Packaging añadido:")
            hp1, hp2, hp3, hp4, hp5, hp6 = st.columns([3, 2, 1.5, 1.5, 0.8, 0.8])
            hp1.markdown("**Insumo Packaging**")
            hp2.markdown("**Cantidad**")
            hp3.markdown("**Costo U.**")
            hp4.markdown("**Subtotal**")
            hp5.markdown("**Editar**")
            hp6.markdown("**Quitar**")

            indice_a_eliminar_pkg = None
            for idx, item in enumerate(st.session_state.borrador_packaging):
                fp1, fp2, fp3, fp4, fp5, fp6 = st.columns([3, 2, 1.5, 1.5, 0.8, 0.8])
                fp1.write(item["nombre"])
                fp2.write(f"{item['cantidad']} {item['unidad']}")
                fp3.write(f"${item['costo_u']:,.2f}")
                fp4.write(f"${item['subtotal']:,.2f}")

                if fp5.button("✏️", key=f"edit_pkg_{idx}", help="Editar packaging"):
                    st.session_state.edit_borrador_pkg_idx = idx
                    st.rerun()

                if fp6.button("🗑️", key=f"del_pkg_{idx}", help="Eliminar packaging"):
                    indice_a_eliminar_pkg = idx

                if st.session_state.edit_borrador_pkg_idx == idx and insumos_packaging:
                    with st.container(border=True):
                        st.markdown(f"**Editando packaging #{idx + 1}:** {item['nombre']}")
                        opciones_pkg = list(insumos_packaging.keys())
                        idx_default_pkg = opciones_pkg.index(item["nombre"]) if item["nombre"] in opciones_pkg else 0

                        epc1, epc2, epc3, epc4 = st.columns([3, 2, 1.5, 1.5])
                        nuevo_nombre_pkg = epc1.selectbox(
                            "Packaging",
                            options=opciones_pkg,
                            index=idx_default_pkg,
                            key=f"edit_pkg_sel_{idx}"
                        )
                        nuevo_pkg_obj = insumos_packaging[nuevo_nombre_pkg]
                        nueva_cant_pkg = epc2.number_input(
                            f"Cantidad ({nuevo_pkg_obj['unidad_medida']})",
                            min_value=0.01,
                            step=1.0,
                            format="%.2f",
                            value=float(item["cantidad"]),
                            key=f"edit_pkg_cant_{idx}"
                        )

                        if epc3.button("💾 Aplicar", key=f"apply_edit_pkg_{idx}", use_container_width=True):
                            nuevo_costo_u = float(nuevo_pkg_obj["costo_unidad"] or 0)
                            st.session_state.borrador_packaging[idx] = {
                                "insumo_id": nuevo_pkg_obj["id"],
                                "nombre": nuevo_pkg_obj["nombre"],
                                "rubro": NOMBRE_RUBRO_PACKAGING,
                                "cantidad": nueva_cant_pkg,
                                "unidad": nuevo_pkg_obj["unidad_medida"],
                                "costo_u": nuevo_costo_u,
                                "subtotal": nueva_cant_pkg * nuevo_costo_u
                            }
                            st.session_state.edit_borrador_pkg_idx = None
                            st.rerun()

                        if epc4.button("✖️ Cancelar", key=f"cancel_edit_pkg_{idx}", use_container_width=True):
                            st.session_state.edit_borrador_pkg_idx = None
                            st.rerun()

            if indice_a_eliminar_pkg is not None:
                st.session_state.borrador_packaging.pop(indice_a_eliminar_pkg)
                st.session_state.edit_borrador_pkg_idx = None
                st.rerun()

        todos_los_items = st.session_state.borrador_ingredientes + st.session_state.borrador_packaging

        if todos_los_items:
            subtotal_ingredientes = sum(item["subtotal"] for item in st.session_state.borrador_ingredientes)
            subtotal_packaging = sum(item["subtotal"] for item in st.session_state.borrador_packaging)
            total_receta = subtotal_ingredientes + subtotal_packaging

            precio_sugerido_calculado = calcular_precio_sugerido(total_receta)

            st.markdown("---")
            st.markdown("#### 💰 Desglose de Costos y Precio de Venta")

            col_met1, col_met2, col_met3, col_met4 = st.columns(4)
            col_met1.metric("Costo Ingredientes", f"${subtotal_ingredientes:,.2f}")
            col_met2.metric("Costo Packaging", f"${subtotal_packaging:,.2f}")
            col_met3.metric("Costo Total Lote", f"${total_receta:,.2f}")
            col_met4.metric("Precio Sugerido (100% Margen)", f"${precio_sugerido_calculado:,.2f}")

            precio_venta_final = st.number_input(
                "Precio Venta Inicial Final ($)",
                min_value=0.0,
                value=precio_sugerido_calculado,
                step=100.0,
                format="%.2f",
                key="new_precio_venta_final"
            )

            cb1, cb2 = st.columns(2)
            if cb1.button("❌ Vaciar Borrador", use_container_width=True, key="btn_clear_new"):
                st.session_state.borrador_ingredientes = []
                st.session_state.borrador_packaging = []
                st.session_state.edit_borrador_ing_idx = None
                st.session_state.edit_borrador_pkg_idx = None
                st.rerun()

            if cb2.button("💾 Guardar Receta y Alta en Catálogo", type="primary", use_container_width=True, key="btn_save_new"):
                if not r_nombre.strip():
                    st.error("Ingresa el nombre de la receta.")
                else:
                    try:
                        rec_res = supabase.table("recetas").insert({
                            "nombre": r_nombre.strip(),
                            "descripcion": r_desc.strip(),
                            "rendimiento_porciones": r_rendimiento,
                            "tiempo_preparacion_min": r_tiempo
                        }).execute()

                        receta_id = rec_res.data[0]["id"]

                        for item in todos_los_items:
                            supabase.table("receta_detalles").insert({
                                "receta_id": receta_id,
                                "insumo_id": item["insumo_id"],
                                "cantidad": item["cantidad"]
                            }).execute()

                        supabase.table("productos").insert({
                            "nombre": r_nombre.strip(),
                            "receta_id": receta_id,
                            "categoria": "Tortas",
                            "precio_venta": precio_venta_final,
                            "stock_actual": 0.0,
                            "activo": True
                        }).execute()

                        st.success(f"🎉 ¡Receta y Producto **'{r_nombre}'** guardados con éxito!")
                        st.session_state.borrador_ingredientes = []
                        st.session_state.borrador_packaging = []
                        st.session_state.edit_borrador_ing_idx = None
                        st.session_state.edit_borrador_pkg_idx = None
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error al guardar: {e}")
