---
name: unity-development
description: Build, test, render and debug Unity 6 projects from an agent, with known traps and fixes. Use for Unity C# work, batch-mode builds and tests, screenshots that come out black, grey or wrong, URP shader variants missing in a player, WebGL builds, Netcode for GameObjects multiplayer checks, and tests while the Editor is open.
---

# Unity development

Unity ships its own agent skills with the `unity` command line. They are the reference for commands and flags. This skill adds the order of work and the traps that cost time in real projects.

## Start
1. Read `ProjectSettings/ProjectVersion.txt`, `Packages/manifest.json` and the project's build or test scripts. Use what is there.
2. Run `unity --version`. If it works, read what you need from the matching official skill: `unity skill show` for the command line, `unity skill show --skill unity-pipeline` for driving an open Editor, `--list` and `--path <file>` for their reference pages. If it is missing, use the Editor binary directly (see [Without the CLI](#without-the-cli)) and ask before installing anything.
3. Run `unity status --project-path <project>`. An open Editor locks the project against batch runs.

| Editor | Compile check | Tests | Pictures |
|---|---|---|---|
| Open, with `com.unity.pipeline` | `unity recompile <project>` | `unity command test run` | `unity command capture game_view` |
| Closed | any batch run, then read the log | `unity test <project> --mode EditMode` | own editor method, see below |

An open Editor belongs to the user. Do not close it, stop its Play Mode or save its scenes to free the project. Check for a clean git state before changing scenes, packages or project settings: many of these edits have no undo.

## Batch runs

```sh
unity test <project> --mode PlayMode --output <results.xml>
unity run <project> --log-file <log> --no-tail -- -executeMethod Namespace.Class.Method
unity build <project> --target StandaloneWindows64 --output <Build/Game.exe>
```

- `-executeMethod` needs a static method in an Editor assembly.
- `BuildPipeline.BuildPlayer` does not throw when a build fails. In your own build method check `report.summary.result` and call `EditorApplication.Exit(1)` unless it is `Succeeded`. Otherwise the run ends with exit code 0 and no build.
- Success means: exit code 0, the output file is new, and the log has no `error CS` or `Exception`.
- The CLI has its own exit codes: `unity run` returned 6 when the method exited with 1, `unity test` returned 8 for a failed test. Treat every value except 0 as a failure.
- Test results come from the report file. No report, or zero tests, is a failure.

## Pictures from batch mode

- Set `ShaderUtil.allowAsyncCompilation = false` before rendering. Otherwise the shaders may not be ready when the picture is taken. In a URP test project the picture was then completely black, even with a warm shader cache and exit code 0. Rendering twice did not help.
- Render the camera into a `RenderTexture`, call `cam.Render()`, then use `ReadPixels` and `EncodeToPNG`. Do not pass `-nographics`.
- Open the picture and look at it. A written file proves nothing.
- Emission colors well above 1 turn white without HDR and tonemapping.

## Tests in an open Editor

Prefer `unity command test run`. PlayMode needs `--async-tests true`, then poll `unity command test status`. If only a script-execution tool is available:

- Start `TestRunnerApi.Execute` from an `EditorApplication.update` handler that removes itself, not directly inside the tool call.
- Do not use `EditorApplication.delayCall`: it may not fire while Unity is in the background.
- Declare the `ICallbacks` class at top level and write the results to a file.

## Player builds

The Editor does not show stripping problems. Start the built player, play the changed part and search `Player.log` for `Exception`.

- **Objects missing in the build, fine in the Editor:** their shader variants were stripped. Compare the quality level and URP asset of the build platform with the one used in the Editor.
- **Flickering, "Blitter is already initialized" after a WebGL build:** a desktop build made in the same run as a WebGL build can lose render-pipeline resources. Switch the build target back, then build the desktop player in a separate run.
- **WebGL** is slow to build; do it last. Restore the previous build target afterwards.

## Netcode for GameObjects

- Prefabs created by a script can keep `GlobalObjectIdHash` 0 in the same session, so spawning fails on clients. Check the value. Reimport the prefab or invoke `NetworkObject.OnValidate` by reflection, then save it.
- `CS0012` about a transport type: add `Unity.Networking.Transport` to the assembly definition.
- Tests that run only as host do not find client bugs such as ownership, distance checks or late joining. Start two player processes, one host and one client, and check both logs.
- WebGL clients need WebSockets enabled on the transport, on the host as well.

## Without the CLI

```sh
<Unity> -batchmode -quit -projectPath <project> -executeMethod Class.Method -logFile <log>
<Unity> -batchmode -projectPath <project> -runTests -testPlatform PlayMode -testResults <results.xml> -logFile <log>
```

Never combine `-runTests` with `-quit`: the Editor may close before the tests ran. The Editor binary is `Editor/Unity.exe` in the version's Unity Hub folder, on macOS `Unity.app/Contents/MacOS/Unity`.

## Before you finish

Report what ran (compile, tests, build, player start, picture) and what did not. Remove temporary editor scripts, test scenes and screenshots you added.
