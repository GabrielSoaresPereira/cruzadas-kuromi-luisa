#!/usr/bin/env python3
"""
Configura versionCode/versionName incrementais e, quando as variáveis de ambiente
de assinatura estão definidas, aplica uma chave fixa ao build debug no Gradle
sem gravar senhas em arquivos do projeto.
"""
import os
import re
import sys

BUILD_GRADLE = os.path.join("android", "app", "build.gradle")


def patch_build_gradle(content: str, version_code: int, use_fixed_signing: bool) -> str:
    # 1) Atualiza versionCode e versionName (garante upgrade limpo no Android)
    content, n_code = re.subn(
        r"\bversionCode\s+\d+",
        f"versionCode {version_code}",
        content,
        count=1,
    )
    if n_code != 1:
        raise RuntimeError("Não foi possível localizar 'versionCode' em android/app/build.gradle.")

    version_name = f"1.0.{version_code}"
    content, n_name = re.subn(
        r'\bversionName\s+"[^"]+"',
        f'versionName "{version_name}"',
        content,
        count=1,
    )
    if n_name != 1:
        raise RuntimeError("Não foi possível localizar 'versionName' em android/app/build.gradle.")

    if not use_fixed_signing:
        return content

    # 2) Injeta signingConfigs.fixed lendo exclusivamente variáveis de ambiente
    if "signingConfigs {" not in content:
        signing_block = """
    signingConfigs {
        fixed {
            storeFile file(System.getenv("ANDROID_KEYSTORE_PATH"))
            storePassword System.getenv("ANDROID_KEYSTORE_PASSWORD")
            keyAlias System.getenv("ANDROID_KEY_ALIAS")
            keyPassword System.getenv("ANDROID_KEY_PASSWORD")
        }
    }
"""
        anchor = "    buildTypes {"
        if anchor not in content:
            raise RuntimeError("Bloco 'buildTypes {' não encontrado em android/app/build.gradle.")
        content = content.replace(anchor, signing_block + "\n" + anchor, 1)

    # 3) Garante buildTypes.debug usando signingConfigs.fixed
    if "signingConfig signingConfigs.fixed" not in content:
        if re.search(r"buildTypes\s*\{[\s\S]*?\bdebug\s*\{", content):
            content = re.sub(
                r"(buildTypes\s*\{[\s\S]*?\bdebug\s*\{)",
                r"\1\n            signingConfig signingConfigs.fixed",
                content,
                count=1,
            )
        else:
            content = re.sub(
                r"(buildTypes\s*\{)",
                r"\1\n        debug {\n            signingConfig signingConfigs.fixed\n        }",
                content,
                count=1,
            )

    if "signingConfig signingConfigs.fixed" not in content:
        raise RuntimeError("Falha ao aplicar signingConfig signingConfigs.fixed em buildTypes.debug.")

    return content


def main() -> int:
    target = sys.argv[1] if len(sys.argv) > 1 else BUILD_GRADLE
    if not os.path.exists(target):
        print(f"ERRO: arquivo não encontrado: {target}", file=sys.stderr)
        return 1

    raw_vc = os.environ.get("ANDROID_VERSION_CODE", "1").strip()
    version_code = max(1, int(raw_vc)) if raw_vc.isdigit() else 1

    ks_path = os.environ.get("ANDROID_KEYSTORE_PATH", "").strip()
    ks_pass = os.environ.get("ANDROID_KEYSTORE_PASSWORD", "")
    key_alias = os.environ.get("ANDROID_KEY_ALIAS", "").strip()
    key_pass = os.environ.get("ANDROID_KEY_PASSWORD", "")

    has_any = any([ks_path, ks_pass, key_alias, key_pass])
    has_all = all([ks_path, ks_pass, key_alias, key_pass]) and os.path.isfile(ks_path)

    if has_any and not has_all:
        print(
            "::warning::Secrets de assinatura incompletos ou keystore ausente; "
            "compilando com chave debug temporária.",
            file=sys.stderr,
        )

    with open(target, "r", encoding="utf-8") as f:
        original = f.read()

    patched = patch_build_gradle(original, version_code, use_fixed_signing=has_all)

    with open(target, "w", encoding="utf-8") as f:
        f.write(patched)

    status = "chave fixa (GitHub Secrets)" if has_all else "chave debug temporária"
    print(f"Gradle atualizado: versionCode={version_code}, versionName=1.0.{version_code}, assinatura={status}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
