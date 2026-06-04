#!/usr/bin/env bash
set -euo pipefail

# 清理本仓库中 pytest 运行后留下的临时目录与缓存目录。
# 用法：
#   bash scripts/cleanup_pytest_temp.sh            # 直接删除
#   以上命令会删除项目中 pytest 留下的临时目录。

dry_run=0
if [[ "${1:-}" == "--dry-run" ]]; then
  dry_run=1
fi

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
project_root="$(cd "${script_dir}/.." && pwd)"
cd "${project_root}"

declare -a exact_targets=(
  ".pytest_tmp"
  "pytest_tmp_nodot"
  "tests/.tmp"
)

declare -a wildcard_targets=(
  "pytest-cache-files-*"
)

declare -a to_delete=()

for name in "${exact_targets[@]}"; do
  if [[ -d "${name}" ]]; then
    to_delete+=("${name}")
  fi
done

for pattern in "${wildcard_targets[@]}"; do
  while IFS= read -r path; do
    [[ -d "${path}" ]] && to_delete+=("${path}")
  done < <(compgen -G "${pattern}" || true)
done

if [[ ${#to_delete[@]} -eq 0 ]]; then
  echo "未发现 pytest 临时目录或缓存目录。"
  exit 0
fi

echo "项目根目录: ${project_root}"
echo "共发现 ${#to_delete[@]} 个待处理目录:"
for path in "${to_delete[@]}"; do
  echo " - ${path}"
done

for path in "${to_delete[@]}"; do
  if [[ ${dry_run} -eq 1 ]]; then
    echo "[dry-run] 将删除: ${path}"
  else
    rm -rf -- "${path}" && echo "[OK] 已删除: ${path}" || echo "[WARN] 删除失败: ${path}"
  fi
done

if [[ ${dry_run} -eq 1 ]]; then
  echo "演练完成，未实际删除任何文件。"
else
  echo "清理完成。"
fi
