#!/bin/bash
set -e

echo "===================================="
echo "    ضغط الصور وتجميعها في CBZ"
echo "===================================="
echo

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# ── تحقق من Python ─────────────────────────────────────────
if ! command -v python3 &>/dev/null; then
    echo "Python غير مثبت، جاري التثبيت..."
    if command -v apt &>/dev/null; then
        sudo apt update -qq && sudo apt install -y python3 python3-pip python3-tk
    elif command -v dnf &>/dev/null; then
        sudo dnf install -y python3 python3-pip python3-tkinter
    elif command -v pacman &>/dev/null; then
        sudo pacman -S --noconfirm python python-pip tk
    elif command -v zypper &>/dev/null; then
        sudo zypper install -y python3 python3-pip python3-tk
    else
        echo "تعذّر التثبيت التلقائي."
        echo "ثبّت Python يدوياً: https://www.python.org/downloads/"
        read -p "اضغط Enter للخروج..."
        exit 1
    fi
fi

# ── تحقق من tkinter ────────────────────────────────────────
if ! python3 -c "import tkinter" &>/dev/null; then
    echo "جاري تثبيت tkinter..."
    if command -v apt &>/dev/null; then
        sudo apt install -y python3-tk
    elif command -v dnf &>/dev/null; then
        sudo dnf install -y python3-tkinter
    elif command -v pacman &>/dev/null; then
        sudo pacman -S --noconfirm tk
    fi
fi

echo "Python موجود، جاري تشغيل البرنامج..."
echo
cd "$SCRIPT_DIR"
python3 compress.py
