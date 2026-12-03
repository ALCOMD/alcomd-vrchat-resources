# VRChat Unity project scaffolds

These archives are exact copies of the template data in ALCOMD v4 commit `e542c4a9a4ff934a5e26664c72fcade44a2dedd2`. The adjacent `LICENSE` preserves the approved MIT notices and accompanies every template output.

| Build input | Path in ALCOMD v4 | SHA-256 |
| --- | --- | --- |
| `unity-2019-2022-projects.zip` | `specs/templates/builtin-scaffolds/v3-projects.zip` | `744f395c10e33383c7fb532fac0ca05ebda84a40c3d97e9a3634926838869bbc` |
| `unity6-projects.zip` | `specs/templates/builtin-scaffolds/unity6-projects.zip` | `7395033e128b692b55cdfca469ca45f2ffdc3c1f290f5e9831042ee35b8cc14e` |

The Unity 2019 and 2022 archive contains 100 Unity project data files previously included in ALCOMD v4. The v4 provenance record identifies their original Git blobs in ALCOMD3 v3 commit `4aa98ae4f18d42c10137278997180dbede991e88`. ALCOMD generated the two Unity 6 projects using Unity 6000.0.67f1 from the licensed Unity 2022 scaffolds.

| Unity Editor | Avatar prefix | Worlds prefix |
| --- | --- | --- |
| 2019.4.31f1 (bd5abf232a62) | `avatars-2019.4.31f1/` | `worlds-2019.4.31f1/` |
| 2022.3.22f1 (887be4894c44) | `avatars-2022.3.22f1/` | `worlds-2022.3.22f1/` |
| 6000.0.67f1 (78a1c2bbeb6a) | `avatars-6000.0.67f1/` | `worlds-6000.0.67f1/` |

Each prefix contains `Assets/`, `Packages/`, and `ProjectSettings/`. The template build strips the selected prefix and includes the license in each output. For Unity 2019, the source manifest declares the family SDK dependency with range `3.x`. The v4 template build preserves that range and sets the locks for `com.vrchat.base` and the family SDK (`com.vrchat.avatars` or `com.vrchat.worlds`) to `3.4.2`. This lock policy applies during template generation. The source archive stays byte-for-byte intact.
