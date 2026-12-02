"""Generate the Xcode 14 project using only Python's standard library.

Run from any directory: python scripts/generate_project.py
Enumerates current Swift sources; it never edits them or copies a friend's files.
"""
from pathlib import Path
import hashlib
import json
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "ReleaseWatch"
PROJECT = ROOT / "ReleaseWatch.xcodeproj"
SECTIONS = {}
IDS = set()


def uid(key):
    return hashlib.sha256(("ReleaseWatch:" + key).encode()).hexdigest()[:24].upper()


def q(value):
    return json.dumps(str(value), ensure_ascii=True)


def array(values):
    return "(" + ", ".join(values) + ("," if values else "") + ")"


def add(kind, key, fields):
    identity = uid(key)
    assert identity not in IDS, key
    IDS.add(identity)
    rendered = " ".join(f"{name} = {value};" for name, value in fields.items())
    SECTIONS.setdefault(kind, []).append(f"\t\t{identity} = {{isa = {kind}; {rendered}}};")
    return identity


swift_files = sorted(APP.rglob("*.swift"))
assert swift_files, "No Swift sources found"
source_refs = []
source_builds = []
for path in swift_files:
    relative = path.relative_to(ROOT).as_posix()
    reference = add("PBXFileReference", "file:" + relative, {
        "lastKnownFileType": "sourcecode.swift", "name": q(path.name),
        "path": q(relative), "sourceTree": "SOURCE_ROOT",
    })
    source_refs.append(reference)
    source_builds.append(add("PBXBuildFile", "build:" + relative, {"fileRef": reference}))

resource_builds = []
resource_refs = []
for relative, file_type in [
    ("ReleaseWatch/Resources/Assets.xcassets", "folder.assetcatalog"),
    ("ReleaseWatch/Resources/sample-releases.json", "text.json"),
]:
    assert (ROOT / relative).exists(), relative
    reference = add("PBXFileReference", "file:" + relative, {
        "lastKnownFileType": file_type, "path": q(relative), "sourceTree": "SOURCE_ROOT",
    })
    resource_refs.append(reference)
    resource_builds.append(add("PBXBuildFile", "build:" + relative, {"fileRef": reference}))

entitlements = add("PBXFileReference", "file:entitlements", {
    "lastKnownFileType": "text.plist.entitlements",
    "path": q("ReleaseWatch/ReleaseWatch.entitlements"), "sourceTree": "SOURCE_ROOT",
})
product = add("PBXFileReference", "product", {
    "explicitFileType": "wrapper.application", "includeInIndex": "0",
    "path": q("ReleaseWatch.app"), "sourceTree": "BUILT_PRODUCTS_DIR",
})
app_group = add("PBXGroup", "app-group", {
    "children": array(source_refs + resource_refs + [entitlements]),
    "name": q("ReleaseWatch"), "sourceTree": q("<group>"),
})
products_group = add("PBXGroup", "products-group", {
    "children": array([product]), "name": q("Products"), "sourceTree": q("<group>"),
})
main_group = add("PBXGroup", "main-group", {
    "children": array([app_group, products_group]), "sourceTree": q("<group>"),
})

package = add("XCRemoteSwiftPackageReference", "firebase-package", {
    "repositoryURL": q("https://github.com/firebase/firebase-ios-sdk"),
    "requirement": "{kind = exactVersion; version = 10.9.0;}",
})
dependencies = []
framework_builds = []
for product_name in ["FirebaseAuth", "FirebaseFirestore"]:
    dependency = add("XCSwiftPackageProductDependency", product_name, {
        "package": package, "productName": product_name,
    })
    dependencies.append(dependency)
    framework_builds.append(add("PBXBuildFile", "framework:" + product_name, {"productRef": dependency}))

def phase(kind, key, builds):
    return add(kind, key, {
        "buildActionMask": "2147483647", "files": array(builds),
        "runOnlyForDeploymentPostprocessing": "0",
    })


sources_phase = phase("PBXSourcesBuildPhase", "sources-phase", source_builds)
frameworks_phase = phase("PBXFrameworksBuildPhase", "frameworks-phase", framework_builds)
resources_phase = phase("PBXResourcesBuildPhase", "resources-phase", resource_builds)
script = '''set -eu
configuration_file="${SRCROOT}/ReleaseWatch/GoogleService-Info.plist"
destination="${TARGET_BUILD_DIR}/${UNLOCALIZED_RESOURCES_FOLDER_PATH}/GoogleService-Info.plist"
if [ -f "$configuration_file" ]; then
    /bin/mkdir -p "$(/usr/bin/dirname "$destination")"
    /bin/cp "$configuration_file" "$destination"
else
    /bin/rm -f "$destination"
    echo "Release Watch: no Firebase configuration. Local Demo remains available."
fi
'''
optional_plist_phase = add("PBXShellScriptBuildPhase", "optional-plist-phase", {
    "alwaysOutOfDate": "1", "buildActionMask": "2147483647", "files": "()",
    "inputPaths": "()", "outputPaths": "()", "name": q("Copy optional Firebase configuration"),
    "runOnlyForDeploymentPostprocessing": "0", "shellPath": q("/bin/sh"),
    "shellScript": q(script), "showEnvVarsInLog": "0",
})

grpc_script = r"""set -eu
# Firebase 10.9.0 ships gRPC frameworks whose bundle IDs contain '+', which newer Xcode rejects during app validation.
frameworks_dir="${TARGET_BUILD_DIR}/${FRAMEWORKS_FOLDER_PATH}"
[ -d "$frameworks_dir" ] || exit 0
for plist in "$frameworks_dir"/*.framework/Info.plist; do
    [ -f "$plist" ] || continue
    identifier=$(/usr/libexec/PlistBuddy -c "Print :CFBundleIdentifier" "$plist" 2>/dev/null || true)
    case "$identifier" in
        *+*)
            cleaned=$(printf '%s' "$identifier" | /usr/bin/sed 's/+/p/g')
            /usr/libexec/PlistBuddy -c "Set :CFBundleIdentifier $cleaned" "$plist"
            echo "Release Watch: framework bundle ID $identifier -> $cleaned"
            ;;
    esac
done
"""
grpc_bundle_id_phase = add("PBXShellScriptBuildPhase", "grpc-bundle-id-phase", {
    "alwaysOutOfDate": "1", "buildActionMask": "2147483647", "files": "()",
    "inputPaths": "()", "outputPaths": "()", "name": q("Fix embedded framework bundle IDs"),
    "runOnlyForDeploymentPostprocessing": "0", "shellPath": q("/bin/sh"),
    "shellScript": q(grpc_script), "showEnvVarsInLog": "0",
})

def build_settings(settings):
    return "{" + " ".join(f"{k} = {v};" for k, v in settings.items()) + "}"


project_configs = []
target_configs = []
for mode in ["Debug", "Release"]:
    settings = {
        "ALWAYS_SEARCH_USER_PATHS": "NO", "CLANG_ENABLE_MODULES": "YES",
        "CLANG_ENABLE_OBJC_ARC": "YES", "CLANG_WARN_BOOL_CONVERSION": "YES",
        "CLANG_WARN_CONSTANT_CONVERSION": "YES", "CLANG_WARN_EMPTY_BODY": "YES",
        "CLANG_WARN_INT_CONVERSION": "YES", "CLANG_WARN_UNREACHABLE_CODE": "YES",
        "COPY_PHASE_STRIP": "NO", "ENABLE_STRICT_OBJC_MSGSEND": "YES",
        "GCC_C_LANGUAGE_STANDARD": "gnu11", "SDKROOT": "iphoneos",
        "IPHONEOS_DEPLOYMENT_TARGET": "16.0", "SWIFT_VERSION": "5.0",
        "DEBUG_INFORMATION_FORMAT": "dwarf" if mode == "Debug" else q("dwarf-with-dsym"),
        "SWIFT_OPTIMIZATION_LEVEL": q("-Onone" if mode == "Debug" else "-O"),
        "ENABLE_TESTABILITY": "YES" if mode == "Debug" else "NO",
        "ONLY_ACTIVE_ARCH": "YES" if mode == "Debug" else "NO",
    }
    if mode == "Debug":
        settings["SWIFT_ACTIVE_COMPILATION_CONDITIONS"] = "DEBUG"
        settings["GCC_PREPROCESSOR_DEFINITIONS"] = array([q("DEBUG=1"), q("$(inherited)")])
    project_configs.append(add("XCBuildConfiguration", "project:" + mode, {
        "buildSettings": build_settings(settings), "name": mode,
    }))
    target = {
        "ASSETCATALOG_COMPILER_APPICON_NAME": "AppIcon",
        "ASSETCATALOG_COMPILER_GLOBAL_ACCENT_COLOR_NAME": "AccentColor",
        "CODE_SIGN_STYLE": "Automatic",
        "CODE_SIGN_ENTITLEMENTS": q("ReleaseWatch/ReleaseWatch.entitlements"),
        "CURRENT_PROJECT_VERSION": "1", "ENABLE_PREVIEWS": "YES",
        "ENABLE_USER_SCRIPT_SANDBOXING": "NO", "GENERATE_INFOPLIST_FILE": "YES",
        "INFOPLIST_KEY_CFBundleDisplayName": q("Release Watch"),
        "INFOPLIST_KEY_LSApplicationCategoryType": q("public.app-category.productivity"),
        "INFOPLIST_KEY_UIApplicationSceneManifest_Generation": "YES",
        "INFOPLIST_KEY_UIApplicationSupportsIndirectInputEvents": "YES",
        "INFOPLIST_KEY_UILaunchScreen_Generation": "YES",
        "INFOPLIST_KEY_UISupportedInterfaceOrientations_iPhone": "UIInterfaceOrientationPortrait",
        "IPHONEOS_DEPLOYMENT_TARGET": "16.0",
        "LD_RUNPATH_SEARCH_PATHS": array([q("$(inherited)"), q("@executable_path/Frameworks")]),
        "MARKETING_VERSION": "1.0", "OTHER_LDFLAGS": array([q("$(inherited)"), q("-ObjC")]),
        "PRODUCT_BUNDLE_IDENTIFIER": "com.student.ReleaseWatch",
        "PRODUCT_NAME": q("$(TARGET_NAME)"), "SUPPORTED_PLATFORMS": q("iphoneos iphonesimulator"),
        "SUPPORTS_MACCATALYST": "NO", "SWIFT_VERSION": "5.0", "TARGETED_DEVICE_FAMILY": "1",
    }
    target_configs.append(add("XCBuildConfiguration", "target:" + mode, {
        "buildSettings": build_settings(target), "name": mode,
    }))

def config_list(key, configs):
    return add("XCConfigurationList", key, {
        "buildConfigurations": array(configs), "defaultConfigurationIsVisible": "0",
        "defaultConfigurationName": "Release",
    })


project_list = config_list("project-config-list", project_configs)
target_list = config_list("target-config-list", target_configs)
target_id = add("PBXNativeTarget", "target", {
    "buildConfigurationList": target_list,
    "buildPhases": array([sources_phase, frameworks_phase, resources_phase, optional_plist_phase, grpc_bundle_id_phase]),
    "buildRules": "()", "dependencies": "()", "name": "ReleaseWatch",
    "packageProductDependencies": array(dependencies), "productName": "ReleaseWatch",
    "productReference": product, "productType": q("com.apple.product-type.application"),
})
project_id = add("PBXProject", "project", {
    "attributes": "{BuildIndependentTargetsInParallel = YES; LastUpgradeCheck = 1400; "
                  "TargetAttributes = {" + target_id + " = {CreatedOnToolsVersion = 14.0; "
                  "ProvisioningStyle = Automatic; SystemCapabilities = {com.apple.Keychain = {enabled = 1;};};};};}",
    "buildConfigurationList": project_list, "compatibilityVersion": q("Xcode 14.0"),
    "developmentRegion": "en", "hasScannedForEncodings": "0",
    "knownRegions": array(["en", "Base"]), "mainGroup": main_group,
    "packageReferences": array([package]), "productRefGroup": products_group,
    "projectDirPath": q(""), "projectRoot": q(""), "targets": array([target_id]),
})

content = "// !$*UTF8*$!\n{\n\tarchiveVersion = 1;\n\tclasses = {};\n\tobjectVersion = 56;\n\tobjects = {\n"
for section, values in sorted(SECTIONS.items()):
    content += f"\n/* Begin {section} section */\n" + "\n".join(values) + f"\n/* End {section} section */\n"
content += "\t};\n\trootObject = " + project_id + ";\n}\n"
PROJECT.mkdir(exist_ok=True)
(PROJECT / "project.pbxproj").write_text(content, encoding="utf-8")

workspace = PROJECT / "project.xcworkspace"
workspace.mkdir(exist_ok=True)
(workspace / "contents.xcworkspacedata").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<Workspace version="1.0"><FileRef location="self:"></FileRef></Workspace>\n',
    encoding="utf-8",
)
scheme = ET.Element("Scheme", LastUpgradeVersion="1400", version="1.3")
build = ET.SubElement(scheme, "BuildAction", parallelizeBuildables="YES", buildImplicitDependencies="YES")
entries = ET.SubElement(build, "BuildActionEntries")
entry = ET.SubElement(entries, "BuildActionEntry", buildForTesting="YES", buildForRunning="YES",
                      buildForProfiling="YES", buildForArchiving="YES", buildForAnalyzing="YES")


def reference(parent):
    ET.SubElement(parent, "BuildableReference", BuildableIdentifier="primary", BlueprintIdentifier=target_id,
                  BuildableName="ReleaseWatch.app", BlueprintName="ReleaseWatch",
                  ReferencedContainer="container:ReleaseWatch.xcodeproj")


reference(entry)
test = ET.SubElement(scheme, "TestAction", buildConfiguration="Debug", selectedDebuggerIdentifier="Xcode.DebuggerFoundation.Debugger.LLDB",
                     selectedLauncherIdentifier="Xcode.IDEFoundation.Launcher.LLDB", shouldUseLaunchSchemeArgsEnv="YES")
ET.SubElement(test, "Testables")
launch = ET.SubElement(scheme, "LaunchAction", buildConfiguration="Debug", selectedDebuggerIdentifier="Xcode.DebuggerFoundation.Debugger.LLDB",
                      selectedLauncherIdentifier="Xcode.IDEFoundation.Launcher.LLDB", launchStyle="0", useCustomWorkingDirectory="NO",
                      ignoresPersistentStateOnLaunch="NO", debugDocumentVersioning="YES", debugServiceExtension="internal", allowLocationSimulation="YES")
reference(ET.SubElement(launch, "BuildableProductRunnable", runnableDebuggingMode="0"))
profile = ET.SubElement(scheme, "ProfileAction", buildConfiguration="Release", shouldUseLaunchSchemeArgsEnv="YES",
                       savedToolIdentifier="", useCustomWorkingDirectory="NO", debugDocumentVersioning="YES")
reference(ET.SubElement(profile, "BuildableProductRunnable", runnableDebuggingMode="0"))
ET.SubElement(scheme, "AnalyzeAction", buildConfiguration="Debug")
ET.SubElement(scheme, "ArchiveAction", buildConfiguration="Release", revealArchiveInOrganizer="YES")
scheme_dir = PROJECT / "xcshareddata/xcschemes"
scheme_dir.mkdir(parents=True, exist_ok=True)
ET.indent(scheme)
ET.ElementTree(scheme).write(scheme_dir / "ReleaseWatch.xcscheme", encoding="utf-8", xml_declaration=True)

assert len(source_builds) == len(swift_files)
print(f"Generated {PROJECT.name}: {len(swift_files)} Swift files; {len(IDS)} objects; Firebase 10.9.0; iOS 16.0.")
