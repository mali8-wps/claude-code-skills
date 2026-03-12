#!/usr/bin/env python3
"""
Citation Verification Tool
验证论文引用的真实性
"""

import re
import requests
from typing import Dict, Optional, Tuple


def extract_doi(citation: str) -> Optional[str]:
    """从引用中提取 DOI"""
    # DOI 模式
    doi_patterns = [
        r'10\.\d{4,9}/[-._;()/:A-Z0-9]+',
        r'doi\.org/(10\.\d{4,9}/[-._;()/:A-Z0-9]+)',
        r'DOI:\s*(10\.\d{4,9}/[-._;()/:A-Z0-9]+)'
    ]

    for pattern in doi_patterns:
        match = re.search(pattern, citation, re.IGNORECASE)
        if match:
            doi = match.group(1) if '(' in pattern else match.group(0)
            return doi.lower()
    return None


def verify_doi(doi: str) -> Dict:
    """
    通过 DOI.org API 验证 DOI

    Returns:
        {
            'valid': bool,
            'title': str,
            'author': list,
            'year': str,
            'publisher': str,
            'error': str
        }
    """
    result = {
        'valid': False,
        'title': '',
        'author': [],
        'year': '',
        'publisher': '',
        'error': ''
    }

    try:
        # 通过 DOI.org 重定向服务验证
        url = f'https://doi.org/{doi}'
        response = requests.head(url, allow_redirects=True, timeout=10)

        if response.status_code == 200:
            result['valid'] = True

            # 尝试从 Crossref API 获取详细信息
            crossref_url = f'https://api.crossref.org/works/{doi}'
            crossref_resp = requests.get(crossref_url, timeout=10)

            if crossref_resp.status_code == 200:
                data = crossref_resp.json()
                if data['status'] == 'ok':
                    message = data['message']
                    result['title'] = message.get('title', [''])[0]
                    result['author'] = [
                        f"{a.get('given', '')} {a.get('family', '')}".strip()
                        for a in message.get('author', [])
                    ]
                    result['year'] = str(message.get('created', {}).get('date-parts', [['']])[0][0])
                    result['publisher'] = message.get('publisher', '')

        elif response.status_code == 404:
            result['error'] = 'DOI 不存在'
        else:
            result['error'] = f'验证失败：HTTP {response.status_code}'

    except requests.RequestException as e:
        result['error'] = f'网络错误：{str(e)}'

    return result


def parse_citation(citation: str) -> Dict:
    """
    解析引用信息

    Returns:
        {
            'doi': str,
            'title': str,
            'authors': list,
            'year': str,
            'venue': str,
            'volume': str,
            'pages': str
        }
    """
    result = {
        'doi': extract_doi(citation),
        'title': '',
        'authors': [],
        'year': '',
        'venue': '',
        'volume': '',
        'pages': ''
    }

    # 提取年份 (4 位数字)
    year_match = re.search(r'\b(19|20)\d{2}\b', citation)
    if year_match:
        result['year'] = year_match.group(0)

    # 提取卷号
    vol_match = re.search(r'vol\.?\s*(\d+)', citation, re.IGNORECASE)
    if vol_match:
        result['volume'] = vol_match.group(1)

    # 提取页码
    page_match = re.search(r'pp\.?\s*(\d+[-–]\d+)', citation, re.IGNORECASE)
    if page_match:
        result['pages'] = page_match.group(1)

    return result


def check_citation(citation: str) -> Dict:
    """
    完整验证引用

    Returns:
        验证报告字典
    """
    # 解析引用
    parsed = parse_citation(citation)

    # 验证 DOI
    doi_result = verify_doi(parsed['doi']) if parsed['doi'] else {
        'valid': False,
        'error': '未找到 DOI'
    }

    # 生成报告
    report = {
        'original_citation': citation,
        'parsed': parsed,
        'doi_verification': doi_result,
        'is_valid': doi_result['valid'],
        'issues': []
    }

    # 检查问题
    if not parsed['doi']:
        report['issues'].append('缺少 DOI')

    if not doi_result['valid']:
        report['issues'].append(f"DOI 验证失败：{doi_result['error']}")

    return report


def format_report(report: Dict) -> str:
    """格式化验证报告"""
    lines = [
        "━" * 60,
        "引用验证报告",
        "━" * 60,
        "",
        "📄 原始引用:",
        report['original_citation'],
        "",
        f"✅ 验证状态：{'真实存在 ✓' if report['is_valid'] else '❌ 验证失败'}",
        ""
    ]

    if report['is_valid']:
        doi_data = report['doi_verification']
        lines.extend([
            "🔍 验证信息:",
            f"  DOI:    {report['parsed']['doi']}",
            f"  标题：  {doi_data.get('title', 'N/A')}",
            f"  作者：  {', '.join(doi_data.get('author', []))}",
            f"  年份：  {doi_data.get('year', 'N/A')}",
            f"  出版商：{doi_data.get('publisher', 'N/A')}"
        ])

    if report['issues']:
        lines.extend([
            "",
            "⚠️  发现的问题:",
            *[f"  • {issue}" for issue in report['issues']]
        ])

    lines.extend([
        "",
        "━" * 60
    ])

    return '\n'.join(lines)


# CLI 入口
if __name__ == '__main__':
    import sys

    if len(sys.argv) > 1:
        citation = ' '.join(sys.argv[1:])
    else:
        print("请输入要验证的引用 (包含 DOI):")
        citation = input()

    report = check_citation(citation)
    print(format_report(report))
