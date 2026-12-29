# (phase, [ (slug, title, one-line outcome, node family, [(group title, [path or dir/ ...])]) ])
PHASES=[
("Start here","From never having opened Godot to two finished games.",[
 ("set-up","Get set up","Install Godot, look around the editor and learn how it thinks.","node",[
   ("About Godot",["about/introduction","about/system_requirements","about/list_of_features","about/faq","about/release_policy","about/complying_with_licenses","about/docs_changelog"]),
   ("First look",["getting_started/introduction/"])]),
 ("core-ideas","Core ideas","Nodes, scenes, scripts, input and signals, one at a time.","node",[("",["getting_started/step_by_step/"])]),
 ("first-2d-game","Your first 2D game","Build Dodge the Creeps from an empty project to a finished game.","n2d",[("",["getting_started/first_2d_game/index","getting_started/first_2d_game/"])]),
 ("first-3d-game","Your first 3D game","Build Squash the Creeps with jumping, monsters, score and animation.","n3d",[("",["getting_started/first_3d_game/index","getting_started/first_3d_game/"])]),
]),
("Build your game","The tools you use every day. Take these in any order.",[
 ("editor","Know the editor","Work faster in the editor and fix it when it misbehaves.","res",[("",["tutorials/editor/index","tutorials/editor/","tutorials/troubleshooting"])]),
 ("gdscript","Write GDScript","The whole language, from variables to static typing.","res",[("",["tutorials/scripting/gdscript/"])]),
 ("scenes-and-code","Scenes and code","Find nodes, switch scenes, pause, autoload and store data.","node",[
   ("Nodes and scenes",["tutorials/scripting/how_to_read_the_godot_api","tutorials/scripting/nodes_and_scene_instances","tutorials/scripting/scene_unique_nodes","tutorials/scripting/overridable_functions","tutorials/scripting/idle_and_physics_processing","tutorials/scripting/groups","tutorials/scripting/scene_tree"]),
   ("Project-wide code",["tutorials/scripting/singletons_autoload","tutorials/scripting/change_scenes_manually","tutorials/scripting/instancing_with_signals","tutorials/scripting/pausing_games","tutorials/scripting/filesystem","tutorials/scripting/resources"]),
   ("More tools",["tutorials/scripting/evaluating_expressions","tutorials/scripting/creating_script_templates","tutorials/scripting/cross_language_scripting","tutorials/scripting/other_languages"])]),
 ("csharp","Write C#","Set up .NET, use Godot from C# and understand its error codes.","res",[
   ("C# in Godot",["tutorials/scripting/c_sharp/index","tutorials/scripting/c_sharp/"]),
   ("Error codes",["tutorials/scripting/c_sharp/diagnostics/"])]),
 ("2d","Make 2D games","Sprites, tilemaps, lights, particles and custom drawing.","n2d",[
   ("Basics",["tutorials/2d/introduction_to_2d","tutorials/2d/canvas_layers","tutorials/2d/2d_transforms","tutorials/2d/2d_movement","tutorials/2d/2d_sprite_animation"]),
   ("Levels",["tutorials/2d/using_tilesets","tutorials/2d/using_tilemaps","tutorials/2d/2d_parallax"]),
   ("Looks",["tutorials/2d/2d_lights_and_shadows","tutorials/2d/particle_systems_2d","tutorials/2d/particle_process_material_2d","tutorials/2d/2d_antialiasing","tutorials/2d/2d_meshes","tutorials/2d/custom_drawing_in_2d"])]),
 ("3d","Make 3D games","Materials, light, cameras, levels, particles and meshes from code.","n3d",[
   ("Basics",["tutorials/3d/introduction_to_3d","tutorials/3d/using_transforms","tutorials/3d/standard_material_3d","tutorials/3d/lights_and_shadows","tutorials/3d/environment_and_post_processing","tutorials/3d/spring_arm","tutorials/3d/3d_rendering_limitations"]),
   ("Levels",["tutorials/3d/csg_tools","tutorials/3d/using_gridmaps","tutorials/3d/using_multi_mesh_instance","tutorials/3d/using_decals","tutorials/3d/3d_text"]),
   ("Global illumination",["tutorials/3d/global_illumination/"]),
   ("Particles and trails",["tutorials/3d/particles/index","tutorials/3d/particles/","tutorials/3d/using_trail_3d"]),
   ("Atmosphere and image quality",["tutorials/3d/volumetric_fog","tutorials/3d/high_dynamic_range","tutorials/3d/physical_light_and_camera_units","tutorials/3d/3d_antialiasing"]),
   ("Large scenes",["tutorials/3d/mesh_lod","tutorials/3d/visibility_ranges","tutorials/3d/occlusion_culling","tutorials/3d/resolution_scaling","tutorials/3d/variable_rate_shading"]),
   ("Meshes from code",["tutorials/3d/procedural_geometry/index","tutorials/3d/procedural_geometry/"])]),
 ("physics","Physics","Bodies, areas, rays and smooth motion.","n3d",[
   ("Bodies and shapes",["tutorials/physics/physics_introduction","tutorials/physics/collision_shapes_2d","tutorials/physics/collision_shapes_3d","tutorials/physics/using_character_body_2d","tutorials/physics/kinematic_character_2d","tutorials/physics/rigid_body","tutorials/physics/using_area_2d","tutorials/physics/ray-casting"]),
   ("Advanced",["tutorials/physics/using_jolt_physics","tutorials/physics/ragdoll_system","tutorials/physics/soft_body","tutorials/physics/large_world_coordinates"]),
   ("Smooth motion",["tutorials/physics/interpolation/"]),
   ("When it goes wrong",["tutorials/physics/troubleshooting_physics_issues"])]),
 ("input","Input","Keyboard, mouse, touch and gamepads.","node",[("",["tutorials/inputs/"])]),
 ("ui","User interface","Menus and HUDs that fit every screen.","ui",[
   ("Layout",["tutorials/ui/index","tutorials/ui/size_and_anchors","tutorials/ui/gui_containers","tutorials/ui/control_node_gallery","tutorials/ui/gui_navigation","tutorials/ui/custom_gui_controls"]),
   ("Style",["tutorials/ui/gui_skinning","tutorials/ui/gui_using_theme_editor","tutorials/ui/gui_theme_type_variations"]),
   ("Text",["tutorials/ui/gui_using_fonts","tutorials/ui/bbcode_in_richtextlabel"]),
   ("Desktop apps",["tutorials/ui/creating_applications"])]),
 ("animation","Animation","Keyframes, skeletons, blend trees and video.","anim",[("",["tutorials/animation/"])]),
 ("audio","Audio","Buses, effects, 3D sound and music timing.","anim",[("",["tutorials/audio/"])]),
 ("assets","Import assets","Images, sounds and 3D models without surprises.","res",[
   ("Import basics",["tutorials/assets_pipeline/import_process","tutorials/assets_pipeline/importing_images","tutorials/assets_pipeline/importing_audio_samples","tutorials/assets_pipeline/importing_translations"]),
   ("3D models",["tutorials/assets_pipeline/importing_3d_scenes/","tutorials/assets_pipeline/retargeting_3d_skeletons","tutorials/assets_pipeline/exporting_3d_scenes"])]),
 ("saving","Files and saving","Save games, load in the background and read files at runtime.","res",[("",["tutorials/io/"])]),
 ("math","Maths for games","Vectors, transforms, curves and randomness.","res",[("",["tutorials/math/"])]),
 ("navigation","Navigation","Characters that find their own way.","n3d",[("",["tutorials/navigation/"])]),
 ("networking","Networking","Multiplayer, web requests and sockets.","node",[("",["tutorials/networking/"])]),
]),
("Polish it","Make it look right and run fast.",[
 ("shaders","Shaders","Write effects that run on the graphics card.","anim",[
   ("Start",["tutorials/shaders/introduction_to_shaders","tutorials/shaders/your_first_shader/","tutorials/shaders/visual_shaders"]),
   ("Techniques",["tutorials/shaders/screen-reading_shaders","tutorials/shaders/using_viewport_as_texture","tutorials/shaders/custom_postprocessing","tutorials/shaders/advanced_postprocessing","tutorials/shaders/making_trees","tutorials/shaders/compute_shaders","tutorials/shaders/converting_glsl_to_godot_shaders","tutorials/shaders/shaders_style_guide"]),
   ("Reference",["tutorials/shaders/shader_reference/"])]),
 ("rendering","Rendering","Renderers, screen sizes, viewports and HDR.","n3d",[("",["tutorials/rendering/"])]),
 ("debug","Debug your game","Read errors, watch values and find leaks.","res",[("",["tutorials/scripting/debug/","tutorials/scripting/logging"])]),
 ("performance","Speed it up","Measure first, then fix what is slow.","res",[("",["tutorials/performance/index","tutorials/performance/"]),("Animating crowds",["tutorials/performance/vertex_animation/"])]),
 ("structure","Structure bigger projects","Keep a growing project easy to change.","node",[("",["tutorials/best_practices/"])]),
]),
("Ship it","Get it to players on every platform.",[
 ("translate","Translate your game","Several languages, right-to-left text and plurals.","ui",[("",["tutorials/i18n/"])]),
 ("export","Export","Windows, macOS, Linux, Android, iOS, web and servers.","res",[
   ("Export basics",["tutorials/export/exporting_projects","tutorials/export/exporting_pcks","tutorials/export/feature_tags","tutorials/export/one-click_deploy"]),
   ("Desktop",["tutorials/export/exporting_for_windows","tutorials/export/changing_application_icon_for_windows","tutorials/export/exporting_for_linux","tutorials/export/exporting_for_macos","tutorials/export/running_on_macos"]),
   ("Mobile, web and servers",["tutorials/export/exporting_for_android","tutorials/export/android_gradle_build","tutorials/export/exporting_for_ios","tutorials/export/exporting_for_visionos","tutorials/export/exporting_for_web","tutorials/export/exporting_for_dedicated_servers"])]),
 ("platforms","Platform features","Plugins and extras for Android, iOS, Linux and the web.","res",[
   ("Android",["tutorials/platform/android/"]),("iOS",["tutorials/platform/ios/"]),("Linux",["tutorials/platform/linux/"]),("Web",["tutorials/platform/web/"])]),
 ("community","Add-ons and community","Find assets, share your own and get help.","node",[
   ("Get help",["community/tutorials","community/channels"]),("Asset Store",["community/asset_store/"]),("Asset Library",["community/asset_library/"])]),
]),
("Go further","Special hardware, the editor's insides and the engine itself.",[
 ("xr","XR","VR and AR headsets, hands and passthrough.","n3d",[
   ("Start",["tutorials/xr/xr_terminology","tutorials/xr/setting_up_xr","tutorials/xr/a_better_xr_start_script","tutorials/xr/xr_action_map","tutorials/xr/openxr_settings","tutorials/xr/deploying_to_android"]),
   ("Moving and hands",["tutorials/xr/introducing_xr_tools","tutorials/xr/basic_xr_locomotion","tutorials/xr/xr_room_scale","tutorials/xr/openxr_hand_tracking","tutorials/xr/openxr_body_tracking","tutorials/xr/openxr_render_models"]),
   ("Mixed reality and display",["tutorials/xr/ar_passthrough","tutorials/xr/openxr_spatial_entities","tutorials/xr/openxr_composition_layers","tutorials/xr/xr_full_screen_effects"]),
   ("Other platforms",["tutorials/xr/webxr_intro","tutorials/xr/visionos_intro","tutorials/xr/mobilevr_intro","tutorials/xr/arcore_intro","tutorials/xr/openvr_intro","tutorials/xr/tiltfive_intro","tutorials/xr/xr_next_steps"])]),
 ("plugins","Extend the editor","Tool scripts, docks, importers and gizmos.","ui",[("",["tutorials/plugins/running_code_in_the_editor","tutorials/plugins/editor/"])]),
 ("cpp","C++ extensions","Add native code without rebuilding the engine.","res",[
   ("godot-cpp",["tutorials/scripting/cpp/","tutorials/scripting/cpp/build_system/"]),("GDExtension interface",["engine_details/engine_api/gdextension/"])]),
 ("upgrade","Upgrade Godot","What changes from version to version.","res",[("",["tutorials/migrating/"])]),
 ("engine","How the engine works","Architecture, custom modules, the editor's code and file formats.","node",[
   ("Architecture",["engine_details/architecture/"]),("Engine modules",["engine_details/engine_api/"]),("The editor's code",["engine_details/editor/"]),("Formats and API docs",["engine_details/file_formats/","engine_details/class_reference/index"])]),
 ("compile","Build the engine","Compile Godot, set up an IDE, debug and profile C++.","res",[
   ("Compile",["engine_details/development/compiling/index","engine_details/development/compiling/"]),("Set up an IDE",["engine_details/development/configuring_an_ide/"]),
   ("Debug the engine",["engine_details/development/debugging/","engine_details/development/debugging/vulkan/"]),("Profile the engine",["engine_details/development/profiling/index","engine_details/development/profiling/"]),
   ("Compatibility",["engine_details/development/handling_compatibility_breakages"])]),
]),
]
