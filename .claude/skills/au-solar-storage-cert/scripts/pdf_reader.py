#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF Standard Reader - 认证标准PDF解析工具

用于读取和搜索认证标准PDF文档，提取关键条款内容。

支持的PDF库（按优先级）:
    1. pymupdf (推荐) - pip install pymupdf
    2. pdfplumber - pip install pdfplumber
    3. pypdf - pip install pypdf
    4. PyPDF2 - pip install PyPDF2

Usage:
    python pdf_reader.py --file <path> [--search <keyword>] [--pages <start-end>]
    python pdf_reader.py --list
    python pdf_reader.py --search-all <keyword>

Example:
    python pdf_reader.py --file "IEC 62619-2022（中文版）.pdf" --search "热失控"
    python pdf_reader.py --file "AS NZS 4777.2-2020(+A1-2021).pdf" --pages 15-25
    python pdf_reader.py --search-all "爬电距离"
"""

import argparse
import sys
import io
import os
from pathlib import Path
from typing import List, Tuple, Optional
from abc import ABC, abstractmethod

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# PDF知识库路径
PDF_STANDARDS_DIR = Path(__file__).parent.parent / "references" / "pdf_standards"


class PDFBackend(ABC):
    """PDF后端抽象类"""

    @abstractmethod
    def open(self, path: Path): pass

    @abstractmethod
    def close(self): pass

    @abstractmethod
    def page_count(self) -> int: pass

    @abstractmethod
    def get_text(self, page_num: int) -> str: pass


class PyMuPDFBackend(PDFBackend):
    """PyMuPDF后端"""

    def __init__(self):
        self.doc = None

    @staticmethod
    def is_available() -> bool:
        try:
            import fitz
            return True
        except ImportError:
            return False

    def open(self, path: Path):
        import fitz
        self.doc = fitz.open(path)

    def close(self):
        if self.doc:
            self.doc.close()

    def page_count(self) -> int:
        return len(self.doc) if self.doc else 0

    def get_text(self, page_num: int) -> str:
        page = self.doc[page_num]
        return page.get_text()


class PDFPlumberBackend(PDFBackend):
    """pdfplumber后端"""

    def __init__(self):
        self.pdf = None

    @staticmethod
    def is_available() -> bool:
        try:
            import pdfplumber
            return True
        except ImportError:
            return False

    def open(self, path: Path):
        import pdfplumber
        self.pdf = pdfplumber.open(path)

    def close(self):
        if self.pdf:
            self.pdf.close()

    def page_count(self) -> int:
        return len(self.pdf.pages) if self.pdf else 0

    def get_text(self, page_num: int) -> str:
        page = self.pdf.pages[page_num]
        return page.extract_text() or ""


class PyPDFBackend(PDFBackend):
    """pypdf/PyPDF2后端"""

    def __init__(self):
        self.reader = None

    @staticmethod
    def is_available() -> bool:
        try:
            import pypdf
            return True
        except ImportError:
            try:
                import PyPDF2
                return True
            except ImportError:
                return False

    def open(self, path: Path):
        try:
            import pypdf
            self.reader = pypdf.PdfReader(str(path))
        except ImportError:
            import PyPDF2
            self.reader = PyPDF2.PdfReader(str(path))

    def close(self):
        pass

    def page_count(self) -> int:
        return len(self.reader.pages) if self.reader else 0

    def get_text(self, page_num: int) -> str:
        page = self.reader.pages[page_num]
        return page.extract_text() or ""


def get_pdf_backend() -> Optional[PDFBackend]:
    """获取可用的PDF后端"""
    backends = [
        ("PyMuPDF (fitz)", PyMuPDFBackend),
        ("pdfplumber", PDFPlumberBackend),
        ("pypdf/PyPDF2", PyPDFBackend),
    ]

    for name, backend_cls in backends:
        if backend_cls.is_available():
            print(f"使用PDF库: {name}")
            return backend_cls()

    return None


def check_dependencies():
    """检查并提示安装依赖"""
    print("=" * 60)
    print("  PDF解析库检测")
    print("=" * 60)
    print()
    print("可用的PDF库:")

    libs = [
        ("pymupdf", "pip install pymupdf", "推荐，功能最强"),
        ("pdfplumber", "pip install pdfplumber", "表格提取好"),
        ("pypdf", "pip install pypdf", "纯Python"),
        ("PyPDF2", "pip install PyPDF2", "pypdf旧版本"),
    ]

    found = False
    for lib, install_cmd, note in libs:
        try:
            __import__(lib.replace("pymupdf", "fitz"))
            print(f"  ✓ {lib:15} - 已安装")
            found = True
        except ImportError:
            print(f"  ✗ {lib:15} - 未安装 ({install_cmd})")

    if not found:
        print()
        print("请安装任意一个PDF库:")
        print("  pip install pymupdf")
        print()
        print("如果网络有问题，可以使用国内镜像:")
        print("  pip install pymupdf -i https://pypi.tuna.tsinghua.edu.cn/simple")

    print("=" * 60)
    return found


def list_pdfs() -> List[Path]:
    """列出所有可用的PDF文件"""
    if not PDF_STANDARDS_DIR.exists():
        print(f"错误: PDF目录不存在: {PDF_STANDARDS_DIR}")
        return []

    pdfs = list(PDF_STANDARDS_DIR.glob("*.pdf"))
    return sorted(pdfs, key=lambda x: x.name)


def print_pdf_list():
    """打印PDF文件列表"""
    pdfs = list_pdfs()
    if not pdfs:
        print("未找到PDF文件")
        return

    print("=" * 70)
    print("  可用的认证标准PDF文档")
    print("=" * 70)
    print()

    categories = {
        "澳洲标准 (AS/NZS)": [],
        "IEC 国际标准": [],
        "欧洲标准 (EN)": [],
        "中国标准 (GB/T)": [],
        "其他": []
    }

    for pdf in pdfs:
        name = pdf.name
        if "AS" in name and "NZS" in name:
            categories["澳洲标准 (AS/NZS)"].append(pdf)
        elif name.startswith("IEC") or "IEC" in name:
            categories["IEC 国际标准"].append(pdf)
        elif "EN" in name or "BS EN" in name:
            categories["欧洲标准 (EN)"].append(pdf)
        elif "GB" in name:
            categories["中国标准 (GB/T)"].append(pdf)
        else:
            categories["其他"].append(pdf)

    for cat, files in categories.items():
        if files:
            print(f"【{cat}】")
            for i, f in enumerate(files, 1):
                size_mb = f.stat().st_size / (1024 * 1024)
                print(f"  {i:2}. {f.name} ({size_mb:.1f}MB)")
            print()

    print("=" * 70)
    print(f"共 {len(pdfs)} 个文件")


def find_pdf(filename: str) -> Optional[Path]:
    """根据文件名查找PDF（支持模糊匹配）"""
    pdfs = list_pdfs()

    for pdf in pdfs:
        if pdf.name == filename:
            return pdf

    for pdf in pdfs:
        if filename.lower() in pdf.name.lower():
            return pdf

    return None


def read_pdf_pages(backend: PDFBackend, start: int, end: int) -> List[Tuple[int, str]]:
    """读取指定页面范围的PDF内容"""
    total_pages = backend.page_count()
    start = max(1, start)
    end = min(total_pages, end)

    pages_content = []
    for page_num in range(start - 1, end):
        text = backend.get_text(page_num)
        if text.strip():
            pages_content.append((page_num + 1, text.strip()))

    return pages_content


def search_in_pdf(backend: PDFBackend, keyword: str, context_lines: int = 3) -> List[Tuple[int, str]]:
    """在PDF中搜索关键词"""
    results = []
    keyword_lower = keyword.lower()
    total_pages = backend.page_count()

    for page_num in range(total_pages):
        text = backend.get_text(page_num)

        if keyword_lower in text.lower():
            lines = text.split('\n')
            matches = []
            for i, line in enumerate(lines):
                if keyword_lower in line.lower():
                    start_idx = max(0, i - context_lines)
                    end_idx = min(len(lines), i + context_lines + 1)
                    context = '\n'.join(lines[start_idx:end_idx])
                    matches.append(context)

            if matches:
                results.append((page_num + 1, '\n---\n'.join(matches)))

    return results


def search_all_pdfs(backend_factory, keyword: str) -> List[Tuple[str, int, str]]:
    """在所有PDF中搜索关键词"""
    pdfs = list_pdfs()
    all_results = []

    print(f"\n在 {len(pdfs)} 个PDF文档中搜索: '{keyword}'")
    print("=" * 70)

    for pdf in pdfs:
        backend = backend_factory()
        try:
            backend.open(pdf)
            results = search_in_pdf(backend, keyword, context_lines=2)
            for page_num, content in results:
                all_results.append((pdf.name, page_num, content))
        except Exception as e:
            print(f"警告: 无法读取 {pdf.name}: {e}")
        finally:
            backend.close()

    return all_results


def print_search_results(results: List, keyword: str):
    """格式化打印搜索结果"""
    if not results:
        print(f"\n未找到包含 '{keyword}' 的内容")
        return

    print(f"\n找到 {len(results)} 处匹配:")
    print("-" * 70)

    for i, item in enumerate(results[:20], 1):
        source, page, content = item[:3] if len(item) == 3 else (item[0], item[1], item[2])
        print(f"\n【{i}】{source} - 第{page}页")
        print("-" * 40)
        # 高亮关键词
        highlighted = content.replace(
            keyword, f"**{keyword}**"
        ).replace(
            keyword.upper(), f"**{keyword.upper()}**"
        ).replace(
            keyword.lower(), f"**{keyword.lower()}**"
        )
        print(highlighted[:500])
        if len(content) > 500:
            print("...")

    if len(results) > 20:
        print(f"\n... 还有 {len(results) - 20} 处匹配未显示")


def main():
    parser = argparse.ArgumentParser(
        description="认证标准PDF解析工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 列出所有可用PDF
  python pdf_reader.py --list

  # 检查依赖
  python pdf_reader.py --check

  # 读取指定PDF的15-25页
  python pdf_reader.py --file "IEC 62619" --pages 15-25

  # 在指定PDF中搜索关键词
  python pdf_reader.py --file "IEC 62619" --search "热失控"

  # 在所有PDF中搜索关键词
  python pdf_reader.py --search-all "爬电距离"
        """
    )

    parser.add_argument("--list", "-l", action="store_true",
                        help="列出所有可用的PDF文件")
    parser.add_argument("--check", "-c", action="store_true",
                        help="检查PDF库依赖")
    parser.add_argument("--file", "-f", type=str,
                        help="指定PDF文件名（支持模糊匹配）")
    parser.add_argument("--pages", "-p", type=str,
                        help="页面范围，如 15-25")
    parser.add_argument("--search", "-s", type=str,
                        help="在指定PDF中搜索关键词")
    parser.add_argument("--search-all", "-S", type=str,
                        help="在所有PDF中搜索关键词")

    args = parser.parse_args()

    # 检查依赖
    if args.check:
        check_dependencies()
        return

    # 列出PDF
    if args.list:
        print_pdf_list()
        return

    # 获取PDF后端
    backend = get_pdf_backend()
    if not backend:
        print("\n错误: 未找到可用的PDF解析库")
        check_dependencies()
        sys.exit(1)

    # 全局搜索
    if args.search_all:
        results = search_all_pdfs(get_pdf_backend, args.search_all)
        print_search_results(results, args.search_all)
        return

    # 需要指定文件的操作
    if not args.file:
        print("错误: 请使用 --file 指定PDF文件，或使用 --list 查看可用文件")
        print("示例: python pdf_reader.py --file \"IEC 62619\" --search \"热失控\"")
        sys.exit(1)

    # 查找PDF
    pdf_path = find_pdf(args.file)
    if not pdf_path:
        print(f"错误: 未找到匹配的PDF文件: {args.file}")
        print("使用 --list 查看可用文件")
        sys.exit(1)

    # 打开PDF
    try:
        backend.open(pdf_path)
    except Exception as e:
        print(f"错误: 无法打开PDF: {e}")
        sys.exit(1)

    try:
        # 搜索
        if args.search:
            results = search_in_pdf(backend, args.search)
            print_search_results([(pdf_path.name, p, c) for p, c in results], args.search)
            return

        # 读取页面
        if args.pages:
            try:
                start, end = map(int, args.pages.split('-'))
            except ValueError:
                print("错误: 页面范围格式错误，应为 start-end，如 15-25")
                sys.exit(1)

            print(f"\n读取: {pdf_path.name}")
            print(f"页面范围: {start}-{end} / 共{backend.page_count()}页")
            print("-" * 70)

            pages = read_pdf_pages(backend, start, end)
            for page_num, content in pages:
                print(f"\n{'='*70}")
                print(f"  第 {page_num} 页")
                print("=" * 70)
                print(content[:2000])
                if len(content) > 2000:
                    print("\n... (内容已截断)")
            return

        # 默认：显示PDF信息
        print(f"\n文件: {pdf_path.name}")
        print(f"页数: {backend.page_count()} 页")
        print(f"大小: {pdf_path.stat().st_size / (1024*1024):.1f} MB")
        print("\n使用 --pages 读取指定页面")
        print("使用 --search 搜索关键词")

    finally:
        backend.close()


if __name__ == "__main__":
    main()
