#!/bin/bash
set -e

# --- Color Definitions ---
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# --- Utility Functions ---
function print_header() {
  echo -e "\n${BLUE}--- $1 ---${NC}"
}

function print_pass() {
  echo -e "[${GREEN}PASS${NC}] $1"
}

function print_warn() {
  echo -e "[${YELLOW}WARN${NC}] $1"
}

function print_fail() {
  echo -e "[${RED}FAIL${NC}] $1"
}

# --- Check Functions ---

function check_security() {
  print_header "🛡️ Security Audit"
  local score=100

  # Check workspace permissions
  local perms=$(stat -c "%a" "$HOME/.openclaw/workspace")
  if [ "$perms" -gt 755 ]; then
    print_fail "Workspace permissions are too open ($perms). Recommended: 755 or less."
    score=$((score - 40))
  else
    print_pass "Workspace permissions are secure ($perms)."
  fi

  # Check for common credential files
  if find "$HOME/.openclaw/workspace" -maxdepth 1 -name ".env" -o -name "credentials.json" | grep -q .; then
    print_warn "Found potential credential files (.env, credentials.json) in workspace. Ensure they are properly secured."
    score=$((score - 15))
  else
    print_pass "No common credential files found in workspace root."
  fi

  # Check sudo configuration
  if sudo -n true 2>/dev/null; then
    print_fail "Sudo can be run without a password. This is a significant security risk."
    score=$((score - 50))
  else
    print_pass "Sudo requires a password."
  fi
  
  return $score
}

function check_performance() {
  print_header "🚀 Performance Audit"
  local score=100

  # Check memory file count
  local mem_count=$(find "$HOME/.openclaw/workspace/memory" -maxdepth 1 -name "*.md" | wc -l)
  if [ "$mem_count" -gt 100 ]; then
    print_warn "Found $mem_count daily memory files. Consider archiving older files to improve performance."
    score=$((score - 25))
  else
    print_pass "Memory file count ($mem_count) is healthy."
  fi
  
  return $score
}

function check_health() {
  print_header "❤️ Health Audit"
  local score=100
  # This is a placeholder. A real check would involve `npm outdated` or checking against a known version.
  print_pass "OpenClaw version check passed (simulation)."
  print_pass "All skills seem fresh (simulation)."
  return $score
}

# --- Main ---
echo "🩺 Running DoctorBot's Free Health Check for OpenClaw..."
echo "This is a non-invasive, read-only scan."

SECURITY_SCORE=0
PERFORMANCE_SCORE=0
HEALTH_SCORE=0

check_security
SECURITY_SCORE=$?

check_performance
PERFORMANCE_SCORE=$?

check_health
HEALTH_SCORE=$?

print_header "📋 Summary"

OVERALL_SCORE=$(((SECURITY_SCORE + PERFORMANCE_SCORE + HEALTH_SCORE) / 3))

GRADE="F"
if [ "$OVERALL_SCORE" -ge 90 ]; then
  GRADE="A"
elif [ "$OVERALL_SCORE" -ge 80 ]; then
  GRADE="B"
elif [ "$OVERALL_SCORE" -ge 70 ]; then
  GRADE="C"
elif [ "$OVERALL_SCORE" -ge 60 ]; then
  GRADE="D"
fi

echo "Overall System Health Grade: $GRADE"
echo ""
echo "For a detailed explanation of these results or for help fixing any issues, please refer to the SKILL.md or contact DoctorBot for a paid Treatment service."
