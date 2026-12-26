# Transferred Extended Skills Catalog (Added 2026-12-23)

All **112 non-colliding specialist skills** from `Automation Studio/.agents/skills/` and global Antigravity config (`~/.gemini/config/skills/`), plus the newly authored **`cinematic-stickman-vs`** skill, have been added to `My Work Studio/.agents/skills/` **without modifying or removing any of the 13 original studio skills** (`126` total folders: `124` with `SKILL.md` plus `gsap` & `stick-figure` engine/helper directories).

---

## Quick Routing Map: New Skills → Existing `studio_pipeline/` Agents

| Studio Agent (`studio_pipeline/`) | Newly Available Specialist Skills in `.agents/skills/` |
| --- | --- |
| **`00_orchestrator/` (`orchestrator_agent`)** | `production-orchestration` *(existing)*, `hyperframes`, `hyperframes-cli`, `hyperframes-core`, `hyperframes-registry`, `visual-style`, `style-sampling`, `website-to-video`, `reverse-any-video`, `remotion-to-hyperframes`, `slideshow`, `still-to-film` |
| **`01_script/` (`script_agent`)** | `retention-storytelling` *(existing)*, `manim-composer`, `cinematic-stickman-vs`, `zach-d-films`, `youtube-to-agent-skills`, `text-to-agent-skills`, `html-to-agent-skills`, `github-repo-to-agent-skills` |
| **`02_character_design/` (`char_design_agent`)** | `character-and-environment-design` *(existing)*, `character-rigging`, `pose-library-design`, `stick-figure`, `svg-character-animation`, `canvas-procedural-animation`, `flux-best-practices`, `bfl-api`, `impeccable` |
| **`03_storyboard/` (`storyboard_agent`)** | `cinematic-camera-direction` *(existing)*, `shot-director`, `cinematic-stickman-vs`, `visual-style`, `motion-graphics`, `beautiful-mermaid`, `d3-viz` |
| **`04_voiceover/` (`vo_agent`)** | `voiceover-direction` *(existing)*, `text-to-speech`, `elevenlabs`, `fish-audio-tts`, `azure-text-to-speech`, `dashscope`, `doubao-tts`, `speech-to-text`, `azure-speech-to-text`, `setup-api-key`, `agents` |
| **`05_sound_effects/` (`sfx_agent`)** | `cinematic-sound-design` *(existing)*, `sound-effects`, `elevenlabs`, `cinematic-stickman-vs`, `hyperframes-media`, `media-use` |
| **`06_qa_reports/` (`qa_director_agent`)** | `animation-quality-assurance` *(existing)*, `character-animation-qa`, `webapp-testing`, `video-understand`, `watch`, `cinematic-stickman-vs` |
| **`07_environment/` (`env_agent`)** | `3d-asset-generation`, `threejs-world-generation`, `threejs-fundamentals`, `threejs-geometry`, `threejs-lighting`, `threejs-materials`, `threejs-textures`, `threejs-shaders`, `threejs-postprocessing`, `threejs-loaders`, `threejs-asset-pipeline`, `tailwind-design-system` |
| **`08_music/` (`music_agent`)** | `cinematic-sound-design` *(existing)*, `music`, `lyria`, `acestep`, `music-to-video`, `elevenlabs`, `cinematic-stickman-vs` |
| **`09_video_generation/` (`video_gen_agent`)** | `ai-video-gen`, `seedance-2-0`, `seedance-2-5`, `kling-official`, `minimax-h3`, `pika-h3-flex`, `atlas-cloud`, `gemini-omni`, `ltx2`, `grok-media`, `comfyui`, `avatar-video`, `create-video`, `faceswap`, `heygen`, `provider-model-refresh`, `provider-refresh-oct23`, `remotion`, `remotion-best-practices`, `manimce-best-practices`, `manimgl-best-practices`, `threejs-animation`, `threejs-interaction`, `threejs-performance`, `threejs-react-three-fiber`, `playwright-recording`, `synthetic-screen-recording`, `hyperframes-animation`, `hyperframes-creative`, `figma` |
| **`10_lipsync_vfx_cleanup/` (`lipsync_vfx_agent`)** | `faceswap`, `video-translate`, `ffmpeg`, `video-edit`, `gsap`, `gsap-core`, `gsap-timeline`, `gsap-plugins`, `gsap-performance`, `gsap-scrolltrigger`, `gsap-utils`, `gsap-react`, `gsap-frameworks`, `framer-motion`, `lottie-bodymovin` |
| **`11_editor_assembly/` (`editor_agent`)** | `editing-and-pacing` *(existing)*, `ffmpeg`, `video-edit`, `video-download`, `rea-video`, `remotion`, `hyperframes`, `hyperframes-cli`, `vercel-composition-patterns`, `vercel-react-best-practices`, `web-design-guidelines` |
| **`12_consistency_librarian/` (`consistency_agent`)** | `visual-style`, `character-animation-qa`, `cinematic-stickman-vs`, `rea-video`, `video-understand` |

---

## Companion Reference Docs Added
- [stickman-vs-production-playbook.md](./stickman-vs-production-playbook.md) — Dark-minimalist VS stickman Python/Pillow/NumPy architecture, 24× speed optimizations, V1→V2 bug/fix log, and quantitative audit checklist.
- [studio-style-bibles-extended.md](./studio-style-bibles-extended.md) — Full 16-style Master Video Production Studio catalog (Ricks Clips, Vox, EngineeredWithin, PixelatePast, Zelva, Zack D. Films, Fern, All Answers, Mythological Shadow-Puppet, CGP Grey, Guldies Claymation, Paint Explainer, MinutePhysics, aimkid, Three D Series, Cozy Ghibli Cooking).
- [zack-d-films-style-bible.md](./zack-d-films-style-bible.md) — Locked frame-grounded technical style bible for Zack D. Films 3D CGI shorts.

## Notes on Cleanliness
- Excluded recursive nested `.agents`, `node_modules`, `.venv`, `.git`, and `__pycache__` during transfer.
- Preserved all 13 original `My Work Studio` skills and all `studio_pipeline/` agent prompts/manifests/PRJ-001 assets intact.
- **No API keys** were copied into any skill or doc file.
