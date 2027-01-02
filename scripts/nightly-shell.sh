#!/bin/bash
# nightly-shell.sh — 夜班的外殼：driver 定棒次，這裡傳棒。
#
# `pulse-nightly.py` 每次推進到下一個交棒點就以 exit 10 停住，並印出一份完整的派工
# （清單在哪、幾筆、規則在 runbook 的哪一節、產物寫到哪個檔）。這支腳本把那份派工
# 原樣餵給一個**獨立的** `claude -p`，寫完再叫 driver 接回去。
#
# 為什麼一棒一個 session，而不是一個 session 裡開 subagent：
#
#   context 最小   每一棒只看到自己那一段的清單，看不到別段的
#   成本可預測     五段各自獨立，一段爆掉不會把整晚的 context 拖著
#   失敗隔離       某一棒寫壞了，driver 在對帳時擋下來，其餘的狀態還在
#   不依賴 subagent  headless 開得了 subagent（2026-09-15 實測），但用不到
#
# 迴圈是 shell 的、判斷是 driver 的、**寫作才是 LLM 的**。這條鏈的核心命題
# （runtime 0 LLM 判斷）在這裡照樣成立：LLM 一個判斷都不做，只寫字。
#
# 用法：
#   scripts/nightly-shell.sh              正常跑（會 commit 與 push）
#   scripts/nightly-shell.sh --no-push    跑完 commit 但不推
#   AI_PULSE_REPO=/path NIGHTLY_MODEL=opus scripts/nightly-shell.sh
#   NIGHTLY_COST_ROWS=/tmp/rows.jsonl scripts/nightly-shell.sh  每一棒另記帳本一行
#                    （Actions 夜班用，收尾由 nightly-cost.py --commit-rows 一起 commit）
#   AI_PULSE_PYTHON=/path/to/python3 scripts/nightly-shell.sh   換一支直譯器
#                    （預設 ~/.venvs/ai-pulse/bin/python3，裝的是 requirements.txt
#                     那份版本，跟 CI 五個 workflow 一致；理由見上面 PY= 那行）
#
# 離開碼沿用 driver 的：0 跑完、1 有事要人看、2 壞了。**不會回 10**：
# 10 是「等你」，而這支腳本就是那個「你」。
set -u

REPO="${AI_PULSE_REPO:-$HOME/Developer/ai-pulse}"
MODEL="${NIGHTLY_MODEL:-sonnet}"
# 逐句核對那一棒用的模型。driver 要看得到兩個名字才肯交棒：一樣就不核對（references/weekly.md〈逐句核對〉）。
CHECK_MODEL="${NIGHTLY_CHECK_MODEL:-opus}"
export NIGHTLY_MODEL="$MODEL" NIGHTLY_CHECK_MODEL="$CHECK_MODEL"
# 2026-09-18：系統 python3（/usr/bin/python3，3.9.6）裝不上 requirements.txt 釘的
# requests==2.33.1（Requires-Python >=3.10），precheck 一碰到需要補抓取的夜晚就以
# ModuleNotFoundError 死在 control probe，被誤判成「機器連不出去」。改用專屬 venv
# （與 CI 五個 workflow 同一份 requirements.txt，版本一致）。
PY="${AI_PULSE_PYTHON:-$HOME/.venvs/ai-pulse/bin/python3}"
# 交棒次數上限。階段表有六個交棒點、三個會退回重寫一次，最多九棒，留一點餘裕；**沒有上限的迴圈會在 driver
# 因為某個沒想到的狀態一直回 10 的時候，整晚反覆叫 claude**，那是會燒錢的失敗模式。
MAX_HANDOFF="${NIGHTLY_MAX_HANDOFF:-10}"

cd "$REPO" || { echo "[fatal] 進不去 $REPO" >&2; exit 2; }
export VAULT_DIR="$PWD"

command -v claude >/dev/null || { echo "[fatal] 找不到 claude CLI" >&2; exit 2; }

# 每一棒的工作樹快照放在 repo 外，跑完就刪。比對用的腳本在第一棒之前複製一份到這裡、之後一律跑副本：
# 寫作端寫得到整個 repo，比對要是跑 repo 裡的碼，寫作端改過的碼會在比對抓到之前被執行
# （scripts/nightly-writer-check.py 開頭寫了是哪幾條路）。
SNAPDIR="$(mktemp -d)" || { echo "[fatal] 開不了快照用的暫存目錄" >&2; exit 2; }
trap 'rm -rf "$SNAPDIR"' EXIT
CHECK="$SNAPDIR/nightly-writer-check.py"
cp scripts/nightly-writer-check.py "$CHECK" || { echo "[fatal] 複製不了寫作端比對腳本" >&2; exit 2; }

for i in $(seq 1 "$MAX_HANDOFF"); do
  out="$("$PY" scripts/pulse-nightly.py run "$@" 2>&1)"
  rc=$?
  printf '%s\n' "$out"
  [ "$rc" -eq 10 ] || exit "$rc"

  # 交棒訊息的第一行長這樣：`[narrative] <stage-id>`。記成本要知道記在哪一段。
  stage="$(printf '%s\n' "$out" | sed -n 's/^\[narrative\] \(.*\)$/\1/p' | head -1)"
  use="$MODEL"
  if printf '%s\n' "$out" | grep -qx '\[model\] check'; then use="$CHECK_MODEL"; fi
  echo "[handoff ${i}] 交給寫作端（stage=${stage} model=${use}）"
  # --setting-sources user：寫作端不載入 repo 的 .claude/settings.json。那裡掛著跑 repo 內 Python 的
  # hook，寫作端先改寫那支腳本，它就會在下面的比對之前、帶著 API key 被執行（PR #117 Codex 審查）。
  # 不用 --bare：它連工具組都換成極簡版（只剩 Bash、Edit、Read，沒有 Write），寫作端建不了交棒檔，
  # 分支實跑 run 47223481053 交棒 8 次全空轉。
  # GIT_DIR 指到不存在的地方：寫作端這個行程裡任何 git 指令（Claude Code 自己也會跑）都找不到 repo、
  # 不讀 .git/config。寫作端先改 config 的 core.fsmonitor 之類，同一個 session 裡的 git 就會執行它，
  # 等不到外殼的比對（Codex 審 #117 第三輪）。寫作端用不到 git。
  # 交出去之前拍一張工作樹快照，寫完再比：寫作端只准寫交棒檔。雲端 routine 由
  # nightly-guard 擋，Actions 上那支 hook 認不得寫作端，這一關由外殼守
  # （references/nightly-driver.md〈外殼〉）。
  snap="$SNAPDIR/before-$i.json"
  "$PY" -I "$CHECK" snapshot "$PWD" "$snap" \
    || { echo "[fatal] 第 $i 棒交出去之前拍不到工作樹快照，不交" >&2; exit 2; }
  # 汙染標記：交出去之前先立、比對過了才拆。比對沒過、寫作端出錯、或這一步被逾時砍掉，
  # 標記都會留著，後面的摘要與收尾看到它就不碰 git、不跑 repo 裡的碼（那些都可能已被寫作端改過；
  # Codex 審 #117 第四輪：比對擋下之後，收尾的 git status 照樣執行了寫作端寫的 fsmonitor）。
  if [ -n "${NIGHTLY_TAINT_MARKER:-}" ]; then
    : > "$NIGHTLY_TAINT_MARKER" || { echo "[fatal] 第 $i 棒立不了汙染標記，不交" >&2; exit 2; }
  fi
  # 第一行的身分句是它判斷自己是誰的唯一線索：沒有那一行，全域 CLAUDE.md 的啟動
  # 序列會讓它去讀 vault 的 profile 與日誌，而那一段工作一個字都用不到。
  resp="$(GIT_DIR="$SNAPDIR/no-git" claude -p "你是 ai-pulse 夜班的**寫作端**。不要跑任何啟動序列、不要讀 vault、不要讀日誌。

$out

照上面那份交棒訊息做：讀它指名的清單、照它指到的規則寫、把結果寫進它指名的那個檔案。

規矩：
- 寫完就停。**不要**自己跑 pulse-nightly.py，不要跑 apply，不要 commit，不要 push。
- 判斷不由你決定：發不發是 gate 的規則決定，你不改 status、不改分數。
- 只依證據寫，不編造。證據不足就照規則標，不要補一個看起來合理的說法。
- 範圍外的事不要做（例如發現腳本有 bug、測試紅了）。把它寫進你的回覆，讓人白天看。
" --setting-sources user --allowedTools "Read Write Edit Glob Grep" --model "$use" --output-format json)"
  crc=$?
  # 寫作端出錯也先比對：它可能寫到一半才壞。
  "$PY" -I "$CHECK" check "$PWD" "$snap" \
    || { echo "[fatal] 寫作端第 $i 棒沒過比對（原因見上一行），停在這裡、不交回 driver" >&2; exit 2; }
  # 寫作端出錯的那一棒標記也留著：收尾只留救援包，不 commit 半套的狀態檔。
  # [soft] 的那兩棒（本週重點）例外：比對過了就當作沒交，driver 下一次記 noted 往下走，不讓整晚的潤稿陪葬。
  if [ $crc -ne 0 ] && printf '%s\n' "$out" | grep -qx '\[soft\]'; then
    echo "[warn] 寫作端第 ${i} 棒失敗（rc=${crc}），這一段可以缺，繼續" >&2
    [ -n "${NIGHTLY_TAINT_MARKER:-}" ] && rm -f "$NIGHTLY_TAINT_MARKER"
    continue
  fi
  if [ $crc -ne 0 ]; then
    echo "[fatal] 寫作端第 ${i} 棒失敗（rc=${crc}）" >&2
    exit 2
  fi
  [ -n "${NIGHTLY_TAINT_MARKER:-}" ] && rm -f "$NIGHTLY_TAINT_MARKER"
  # 把回覆印出來給人看，順手把這一棒的花費記進狀態檔。**一晚花多少錢，在此之前
  # 沒有任何地方在記**——而「這條鏈很便宜」跟「沒有人在量」長得一模一樣。
  usd="$(printf '%s' "$resp" | "$PY" -c "
import json, sys
try:
    d = json.load(sys.stdin)
except ValueError:
    print('', end=''); sys.exit()
sys.stderr.write((d.get('result') or '') + '\n')
c = d.get('total_cost_usd')
print('' if c is None else c, end='')
")"
  [ -n "$usd" ] && "$PY" scripts/pulse-nightly.py cost --stage "$stage" --usd "$usd"
  # Actions 上另外把這一棒記成帳本一行（_probe/nightly-cost.jsonl 的格式），先放 repo 外的
  # 暫存檔，收尾由 workflow 一起 commit。記不到不擋這一晚，但要印出來。
  if [ -n "${NIGHTLY_COST_ROWS:-}" ]; then
    printf '%s' "$resp" | "$PY" scripts/nightly-cost.py --cli-row --out "$NIGHTLY_COST_ROWS" \
      || echo "[warn] 第 $i 棒的成本沒記進帳本暫存檔（原因見上一行）" >&2
  fi
done

echo "[fatal] 交棒 $MAX_HANDOFF 次還沒跑完——driver 可能卡在某個狀態一直回 10" >&2
exit 2
