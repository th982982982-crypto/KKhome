#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Biên dịch VBAN/Cuc-Thue_So-tay-thue-dien-tu-TNDN-2026.pdf thành
src/legal-docs/so-tay-tndn-2026/index.html, đồng thời cập nhật
summaries.json và cross-refs.json cho toàn bộ 113 mục
(9 Chủ đề tổng quan + 100 Câu hỏi tình huống + 4 Phần kết/Phụ lục).
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

import json
import re
import os
import html as htmllib
import importlib.util
import pypdf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF_PATH = os.path.join(ROOT, 'VBAN', 'Cuc-Thue_So-tay-thue-dien-tu-TNDN-2026.pdf')
OUT_DIR = os.path.join(ROOT, 'src', 'legal-docs', 'so-tay-tndn-2026')
SUMMARIES_FILE = os.path.join(ROOT, 'src', 'lib', 'legal', 'summaries.json')
CROSSREFS_FILE = os.path.join(ROOT, 'src', 'lib', 'legal', 'cross-refs.json')

reader = pypdf.PdfReader(PDF_PATH)
pages = [page.extract_text() or '' for page in reader.pages]
print(f"Extracted {len(pages)} pages from PDF.")

CHAPTERS_DEF = [
    {
        'num': 1,
        'label': 'Chủ đề 01',
        'title': 'Chính sách miễn thuế doanh nghiệp siêu nhỏ & quy định chuyển tiếp',
        'chuong': 'Chủ đề 01 — Miễn thuế DN siêu nhỏ & chuyển tiếp',
        'q_start': 1, 'q_end': 8,
        'overview_page': 4,
        'q_pages': [5, 6]
    },
    {
        'num': 2,
        'label': 'Chủ đề 02',
        'title': 'Thuế suất theo quy mô doanh thu & phương pháp xác định',
        'chuong': 'Chủ đề 02 — Thuế suất theo quy mô doanh thu',
        'q_start': 9, 'q_end': 12,
        'overview_page': 8,
        'q_pages': [9]
    },
    {
        'num': 3,
        'label': 'Chủ đề 03',
        'title': 'Thời điểm và phương pháp xác định doanh thu tính thuế',
        'chuong': 'Chủ đề 03 — Thời điểm & phương pháp tính doanh thu',
        'q_start': 13, 'q_end': 23,
        'overview_page': 11,
        'q_pages': [12, 13]
    },
    {
        'num': 4,
        'label': 'Chủ đề 04',
        'title': 'Chi phí được trừ & hạ ngưỡng thanh toán không dùng tiền mặt xuống 5 triệu đồng',
        'chuong': 'Chủ đề 04 — Điều kiện chi phí & thanh toán tiền mặt',
        'q_start': 24, 'q_end': 25,
        'overview_page': 15,
        'q_pages': [16]
    },
    {
        'num': 5,
        'label': 'Chủ đề 05',
        'title': 'Khấu trừ bổ sung R&D 200%, Quỹ KH&CN & chi phí cộng đồng',
        'chuong': 'Chủ đề 05 — Khuyến khích đầu tư, R&D & tài trợ',
        'q_start': 26, 'q_end': 46,
        'overview_page': 18,
        'q_pages': [19, 20, 21, 22]
    },
    {
        'num': 6,
        'label': 'Chủ đề 06',
        'title': 'Chi phí không được trừ & giới hạn khống chế nhân sự, tài chính',
        'chuong': 'Chủ đề 06 — Chi phí không được trừ & giới hạn khống chế',
        'q_start': 47, 'q_end': 69,
        'overview_page': 24,
        'q_pages': [25, 26, 27, 28]
    },
    {
        'num': 7,
        'label': 'Chủ đề 07',
        'title': 'Thu nhập chịu thuế khác & nguyên tắc chuyển lỗ tối đa 5 năm',
        'chuong': 'Chủ đề 07 — Thu nhập khác & nguyên tắc chuyển lỗ',
        'q_start': 70, 'q_end': 75,
        'overview_page': 30,
        'q_pages': [31]
    },
    {
        'num': 8,
        'label': 'Chủ đề 08',
        'title': 'Đặc quyền miễn thuế TNDN lĩnh vực xanh & an sinh xã hội',
        'chuong': 'Chủ đề 08 — Miễn thuế lĩnh vực xanh & an sinh xã hội',
        'q_start': 76, 'q_end': 88,
        'overview_page': 33,
        'q_pages': [34, 35]
    },
    {
        'num': 9,
        'label': 'Chủ đề 09',
        'title': 'Thuế suất ưu đãi 10%, 17%, thời gian miễn giảm & địa bàn ưu đãi',
        'chuong': 'Chủ đề 09 — Thuế suất ưu đãi & địa bàn',
        'q_start': 89, 'q_end': 100,
        'overview_page': 37,
        'q_pages': [38, 39]
    }
]


def strip_footer(text):
    """Chỉ cắt bỏ phần chân trang cố định (từ BỘ TÀI CHÍNH – CỤC THUẾ / BAN PHÁP CHẾ trở đi),
    giữ nguyên 100% nội dung thân trang bao gồm các dòng Căn cứ pháp lý dẫn Nghị định 141/2026 & 320/2025."""
    idx = text.find('BỘ TÀI CHÍNH – CỤC THUẾ / BAN PHÁP CHẾ')
    if idx >= 0:
        text = text[:idx]
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    return '\n'.join(lines)


def clean_spaces(s):
    return re.sub(r'\s+', ' ', s).strip()


def format_answer_lines(ans_raw):
    """Giữ cấu trúc rõ ràng cho các câu trả lời có công thức hoặc ghi chú riêng dòng (vd Câu 8)."""
    raw_lines = [l.strip() for l in ans_raw.split('\n') if l.strip()]
    paras = []
    buf = []
    for ln in raw_lines:
        is_special = (
            ln.startswith('•')
            or ln.startswith('*')
            or ln.startswith('Thuế TNDN')
            or bool(re.match(r'^[-–—]\s+', ln))
        )
        if is_special and buf:
            paras.append(clean_spaces(' '.join(buf)))
            buf = [ln]
        else:
            buf.append(ln)
    if buf:
        paras.append(clean_spaces(' '.join(buf)))
    return paras


def smart_tldr(text, max_len=280):
    """Trả về tóm tắt trọn câu, không bao giờ cắt cụt giữa từ."""
    s = clean_spaces(text).lstrip('•*- ').strip()
    if len(s) <= max_len:
        return s
    # Ưu tiên cắt tại dấu chấm hết câu
    cut = s[:max_len]
    last_dot = cut.rfind('. ')
    if last_dot >= 80:
        return cut[:last_dot + 1].strip()
    last_sp = cut.rfind(' ')
    return (cut[:last_sp] if last_sp > 60 else cut).rstrip(',;:') + '…'


outline = []
summaries_map = {}
so_tay_refs = {}

# 1. Xử lý 9 Chủ đề & 100 Câu hỏi tình huống
for ch in CHAPTERS_DEF:
    ch_num = ch['num']
    ch_id = f"cd_{ch_num}"

    # 1a. Tổng quan Chủ đề
    ov_raw = strip_footer(pages[ch['overview_page'] - 1])
    ov_lines = [l.strip() for l in ov_raw.split('\n') if l.strip()]

    mode = 'intro'
    intro_paras = []
    points = []
    van_ban_line = ''
    curr_p = []

    for line in ov_lines:
        if 'TỔNG QUAN CHÍNH SÁCH' in line or 'Tóm tắt chính sách' in line:
            continue
        if 'CÁC ĐIỂM CỐT LÕI' in line:
            if curr_p:
                intro_paras.append(clean_spaces(' '.join(curr_p)))
                curr_p = []
            mode = 'points'
            continue
        if 'Văn bản áp dụng chủ đạo' in line:
            if curr_p:
                if mode == 'points':
                    points.append(clean_spaces(' '.join(curr_p)).lstrip('✔💡•- ').strip())
                else:
                    intro_paras.append(clean_spaces(' '.join(curr_p)))
                curr_p = []
            van_ban_line = clean_spaces(line)
            mode = 'van_ban'
            continue
        if mode == 'van_ban':
            van_ban_line = clean_spaces(van_ban_line + ' ' + line)
            continue

        if mode == 'intro':
            curr_p.append(line)
            if line.endswith('.'):
                # Ghép đoạn nếu dòng kết thúc dấu chấm và đoạn đã đủ dài
                joined = clean_spaces(' '.join(curr_p))
                if len(joined) >= 180:
                    intro_paras.append(joined)
                    curr_p = []
        elif mode == 'points':
            if line.startswith(('✔', '💡', '•')):
                if curr_p:
                    points.append(clean_spaces(' '.join(curr_p)).lstrip('✔💡•- ').strip())
                    curr_p = []
                curr_p.append(line)
            else:
                curr_p.append(line)

    if curr_p:
        if mode == 'points':
            points.append(clean_spaces(' '.join(curr_p)).lstrip('✔💡•- ').strip())
        else:
            intro_paras.append(clean_spaces(' '.join(curr_p)))

    ov_blocks = [{'k': 'h3', 't': f"Tóm tắt chính sách & Định hướng tuân thủ (Câu {ch['q_start']} – Câu {ch['q_end']})"}]
    for p in intro_paras:
        ov_blocks.append({'k': 'p', 't': p})
    if points:
        ov_blocks.append({'k': 'h3', 't': 'Các điểm cốt lõi doanh nghiệp cần đặc biệt lưu ý'})
        for pt in points:
            ov_blocks.append({'k': 'p', 't': f"✔ {pt}"})
    if van_ban_line:
        ov_blocks.append({'k': 'basis', 't': van_ban_line})

    outline.append({
        'id': ch_id,
        'code': ch['label'],
        'title': f"{ch['label']}. {ch['title']}",
        'shortTitle': f"Tổng quan: {ch['title']}",
        'chuong': ch['chuong'],
        'muc': '',
        'content': ov_blocks
    })

    summaries_map[ch_id] = {
        'tldr': smart_tldr(intro_paras[0] if intro_paras else ch['title'], 320),
        'points': [f"Phạm vi tra cứu: Câu {ch['q_start']} đến Câu {ch['q_end']}."] + points[:3]
    }

    # 1b. Các Câu hỏi trong Chủ đề
    raw_q_text = '\n'.join(strip_footer(pages[p_idx - 1]) for p_idx in ch['q_pages'])

    for q_num in range(ch['q_start'], ch['q_end'] + 1):
        q_id = f"st_{q_num}"
        m_start = re.search(rf'(?m)^CÂU\s+{q_num}\b', raw_q_text)
        if not m_start:
            raise RuntimeError(f"Không tìm thấy CÂU {q_num} trong trang {ch['q_pages']}")

        start_pos = m_start.start()
        if q_num < ch['q_end']:
            m_next = re.search(rf'(?m)^CÂU\s+{q_num + 1}\b', raw_q_text[start_pos + 6:])
            end_pos = start_pos + 6 + m_next.start() if m_next else len(raw_q_text)
        else:
            end_pos = len(raw_q_text)

        block = raw_q_text[start_pos:end_pos].strip()

        q_title_match = re.search(r'CÂU\s+\d+\s+(.*?)(?=\bTRẢ LỜI\b|$)', block, re.DOTALL)
        q_title = clean_spaces(q_title_match.group(1).replace('\n', ' ')) if q_title_match else f"Tình huống số {q_num}"

        ans_part = block[block.find("TRẢ LỜI") + 7:].strip() if "TRẢ LỜI" in block else block

        legal_basis = ''
        m_legal = re.search(r'(CĂN CỨ PHÁP LÝ:?\s*.*)$', ans_part, re.DOTALL | re.IGNORECASE)
        if m_legal:
            legal_basis = clean_spaces(m_legal.group(1).replace('\n', ' '))
            legal_basis = re.sub(r'^CĂN CỨ PHÁP LÝ:?\s*⚖?\s*', '', legal_basis, flags=re.IGNORECASE).strip()
            ans_text = ans_part[:m_legal.start()].strip()
        else:
            ans_text = ans_part

        ans_paras = format_answer_lines(ans_text)
        ans_flat = ' '.join(ans_paras)

        q_blocks = [{'k': 'ans', 'lines': ans_paras}]
        if legal_basis:
            q_blocks.append({'k': 'basis', 't': legal_basis})
        elif q_num == 90:
            q_blocks.append({'k': 'basis', 't': 'Điều 12 Nghị định số 320/2025/NĐ-CP (theo Ma trận đối chiếu Phụ lục II).'})

        outline.append({
            'id': q_id,
            'code': f"Câu {q_num}",
            'title': f"Câu {q_num}. {q_title}",
            'shortTitle': q_title,
            'chuong': ch['chuong'],
            'muc': '',
            'content': q_blocks
        })

        pts_q = []
        if legal_basis:
            pts_q.append(f"Căn cứ pháp lý: {legal_basis}")
        elif q_num == 90:
            pts_q.append("Căn cứ pháp lý: Điều 12 Nghị định số 320/2025/NĐ-CP (Phụ lục II).")
        summaries_map[q_id] = {
            'tldr': smart_tldr(ans_flat, 320),
            'points': pts_q
        }

        # Xây dựng cross-refs chính xác cho từng câu hỏi từ Căn cứ pháp lý + Phụ lục II
        refs = []
        seen_ref = set()

        def push_ref(slug, anchor, label, kind='guidance'):
            key = (slug, anchor)
            if key not in seen_ref:
                seen_ref.add(key)
                refs.append({'kind': kind, 'targetSlug': slug, 'targetAnchor': anchor, 'label': label})

        # Bắt chính xác "Điều X Nghị định (số) 320/2025" trong căn cứ pháp lý
        for dm in re.finditer(r'Điều\s+(\d+)[^.;]*?Nghị định[^.;]*?320/2025', legal_basis):
            dno = int(dm.group(1))
            if 1 <= dno <= 26:
                push_ref('nd320', f'nd320_{dno}', f'NĐ 320/2025 — Điều {dno} (căn cứ trực tiếp)')

        # Bổ sung theo Ma trận Phụ lục II & liên kết Luật gốc / sửa đổi
        if 1 <= q_num <= 8:
            push_ref('nd320', 'nd320_4', 'NĐ 320/2025 — Điều 4: Thu nhập được miễn thuế (bổ sung bởi NĐ 141/2026)')
            if q_num <= 5:
                push_ref('nd320', 'nd320_2', 'NĐ 320/2025 — Điều 2: Người nộp thuế & tiêu chuẩn DN siêu nhỏ')
            push_ref('luat-09', 'luat-09_3', 'Luật 09/2026 — Điều 3: Bổ sung khoản 14a Điều 4 Luật Thuế TNDN', 'related')
            push_ref('luat-33', 'luat-33_1', 'Cập nhật từ 01/01/2027 → Luật 33/2026: Miễn thuế 3 năm DNNVV & ngưỡng 10 tỷ đồng', 'amendment')
        elif 9 <= q_num <= 12:
            push_ref('nd320', 'nd320_11', 'NĐ 320/2025 — Điều 11: Thuế suất theo quy mô doanh thu (15%, 17%, 20%)')
            push_ref('luat-67', 'rates', 'Luật 67/2025 — Điều 10: Thuế suất thuế TNDN', 'related')
        elif 13 <= q_num <= 23:
            push_ref('nd320', 'nd320_8', 'NĐ 320/2025 — Điều 8: Thời điểm & phương pháp xác định doanh thu')
            push_ref('tt20', 'tt20_5', 'TT 20/2026 — Điều 5: Thời điểm xác định doanh thu', 'guidance')
        elif 24 <= q_num <= 25:
            push_ref('nd320', 'nd320_9', 'NĐ 320/2025 — Điều 9: Điều kiện chi phí được trừ & thanh toán từ 5 triệu')
            push_ref('luat-108', 'luat-108_1', 'Luật Quản lý thuế 108/2025 — Hóa đơn điện tử & quản lý thuế', 'related')
            push_ref('nd254', 'nd254_1', 'NĐ 254/2026 — Hóa đơn điện tử, chứng từ điện tử', 'related')
        elif 26 <= q_num <= 46:
            push_ref('nd320', 'nd320_9', 'NĐ 320/2025 — Điều 9: Các khoản chi được trừ & R&D 200%')
            if q_num == 28:
                push_ref('nd320', 'nd320_20', 'NĐ 320/2025 — Điều 20: Miễn thuế, giảm thuế có thời hạn')
            if q_num == 29:
                push_ref('nd320', 'nd320_17', 'NĐ 320/2025 — Điều 17: Hoạt động khoa học, công nghệ & R&D')
                push_ref('nd320', 'nd320_22', 'NĐ 320/2025 — Điều 22: Trích lập Quỹ phát triển KH&CN')
            if q_num == 30:
                push_ref('nd320', 'nd320_22', 'NĐ 320/2025 — Điều 22: Quỹ phát triển khoa học và công nghệ')
            push_ref('tt20', 'tt20_3', 'TT 20/2026 — Điều 3: Hồ sơ khoản chi được trừ', 'guidance')
        elif 47 <= q_num <= 69:
            push_ref('nd320', 'nd320_10', 'NĐ 320/2025 — Điều 10: Các khoản chi không được trừ & mức khống chế')
            if q_num in (58, 67, 68, 69):
                push_ref('nd132', 'nd132_1', 'NĐ 132/2020 — Giao dịch liên kết & trần lãi vay 30% EBITDA', 'related')
                push_ref('nd255', 'nd255_1', 'NĐ 255/2026 — Giao dịch liên kết (thay NĐ 132 từ 01/07/2026)', 'related')
        elif 70 <= q_num <= 75:
            if q_num in (70, 75):
                push_ref('nd320', 'nd320_3', 'NĐ 320/2025 — Điều 3: Thu nhập chịu thuế khác')
            elif q_num == 71:
                push_ref('nd320', 'nd320_6', 'NĐ 320/2025 — Điều 6: Thu nhập chịu thuế & bù trừ thu nhập')
            elif q_num in (72, 73):
                push_ref('nd320', 'nd320_7', 'NĐ 320/2025 — Điều 7: Xác định lỗ và chuyển lỗ tối đa 5 năm')
            elif q_num == 74:
                push_ref('nd320', 'nd320_14', 'NĐ 320/2025 — Điều 14: Chuyển nhượng, sáp nhập, giải thể')
        elif 76 <= q_num <= 88:
            push_ref('nd320', 'nd320_4', 'NĐ 320/2025 — Điều 4: Thu nhập được miễn thuế TNDN')
            push_ref('luat-67', 'exempt-income', 'Luật 67/2025 — Điều 4: Thu nhập được miễn thuế', 'related')
        elif 89 <= q_num <= 100:
            if q_num == 90:
                push_ref('nd320', 'nd320_12', 'NĐ 320/2025 — Điều 12: Phương pháp tính thuế & thuế nộp ở nước ngoài')
            elif q_num in (91, 92, 93, 100):
                push_ref('nd320', 'nd320_19', 'NĐ 320/2025 — Điều 19: Thuế suất ưu đãi 10%, 17%')
            elif q_num in (94, 95, 96):
                push_ref('nd320', 'nd320_20', 'NĐ 320/2025 — Điều 20: Miễn thuế, giảm thuế có thời hạn')
            else:
                push_ref('nd320', 'nd320_23', 'NĐ 320/2025 — Điều 23: Điều kiện & nguyên tắc áp dụng ưu đãi')

        so_tay_refs[q_id] = refs

# Cross-refs cho 9 Chủ đề tổng quan
CHAPTER_REFS = {
    'cd_1': [
        {'kind': 'guidance', 'targetSlug': 'nd320', 'targetAnchor': 'nd320_4', 'label': 'NĐ 320/2025 — Điều 4: Thu nhập miễn thuế (bổ sung bởi NĐ 141/2026)'},
        {'kind': 'amendment', 'targetSlug': 'luat-33', 'targetAnchor': 'luat-33_1', 'label': 'Luật 33/2026 (từ 01/01/2027) — Miễn thuế 3 năm DNNVV & ngưỡng 10 tỷ đồng'}
    ],
    'cd_2': [
        {'kind': 'guidance', 'targetSlug': 'nd320', 'targetAnchor': 'nd320_11', 'label': 'NĐ 320/2025 — Điều 11: Thuế suất 15%, 17%, 20%'},
        {'kind': 'related', 'targetSlug': 'luat-67', 'targetAnchor': 'rates', 'label': 'Luật 67/2025 — Điều 10: Thuế suất thuế TNDN'}
    ],
    'cd_3': [
        {'kind': 'guidance', 'targetSlug': 'nd320', 'targetAnchor': 'nd320_8', 'label': 'NĐ 320/2025 — Điều 8: Doanh thu tính thuế TNDN'},
        {'kind': 'guidance', 'targetSlug': 'tt20', 'targetAnchor': 'tt20_5', 'label': 'TT 20/2026 — Điều 5: Thời điểm xác định doanh thu'}
    ],
    'cd_4': [
        {'kind': 'guidance', 'targetSlug': 'nd320', 'targetAnchor': 'nd320_9', 'label': 'NĐ 320/2025 — Điều 9: Chi phí được trừ & ngưỡng 5 triệu đồng'},
        {'kind': 'related', 'targetSlug': 'nd254', 'targetAnchor': 'nd254_1', 'label': 'NĐ 254/2026 — Hóa đơn điện tử, chứng từ điện tử'}
    ],
    'cd_5': [
        {'kind': 'guidance', 'targetSlug': 'nd320', 'targetAnchor': 'nd320_9', 'label': 'NĐ 320/2025 — Điều 9: Chi phí được trừ & R&D 200%'},
        {'kind': 'guidance', 'targetSlug': 'nd320', 'targetAnchor': 'nd320_22', 'label': 'NĐ 320/2025 — Điều 22: Trích lập Quỹ phát triển KH&CN'}
    ],
    'cd_6': [
        {'kind': 'guidance', 'targetSlug': 'nd320', 'targetAnchor': 'nd320_10', 'label': 'NĐ 320/2025 — Điều 10: Chi phí không được trừ'},
        {'kind': 'related', 'targetSlug': 'nd255', 'targetAnchor': 'nd255_1', 'label': 'NĐ 255/2026 — Giao dịch liên kết (thay NĐ 132/2020 từ 01/07/2026)'}
    ],
    'cd_7': [
        {'kind': 'guidance', 'targetSlug': 'nd320', 'targetAnchor': 'nd320_7', 'label': 'NĐ 320/2025 — Điều 7: Xác định lỗ và chuyển lỗ tối đa 5 năm'}
    ],
    'cd_8': [
        {'kind': 'guidance', 'targetSlug': 'nd320', 'targetAnchor': 'nd320_4', 'label': 'NĐ 320/2025 — Điều 4: Thu nhập được miễn thuế'}
    ],
    'cd_9': [
        {'kind': 'guidance', 'targetSlug': 'nd320', 'targetAnchor': 'nd320_19', 'label': 'NĐ 320/2025 — Điều 19: Thuế suất ưu đãi 10%, 17%'},
        {'kind': 'guidance', 'targetSlug': 'nd320', 'targetAnchor': 'nd320_20', 'label': 'NĐ 320/2025 — Điều 20: Thời gian miễn, giảm thuế'}
    ]
}
so_tay_refs.update(CHAPTER_REFS)

# 2. Phần kết & Phụ lục (khớp nguyên bản trang 40–45 PDF)
loi_ket_blocks = [
    {'k': 'h3', 't': 'LỜI KẾT TỪ BAN BIÊN SOẠN — KHUYẾN NGHỊ QUẢN TRỊ THUẾ DÀNH CHO DOANH NGHIỆP'},
    {'k': 'p', 't': 'Sự tương tác chính sách giữa Nghị định số 320/2025/NĐ-CP và Nghị định số 141/2026/NĐ-CP tạo khung quản trị thuế mới cho doanh nghiệp năm 2026. Việc nắm vững ngưỡng miễn thuế, biểu thuế suất theo quy mô, điều kiện chi phí được trừ và nguyên tắc ưu đãi địa bàn giúp doanh nghiệp chủ động dòng tiền, giảm rủi ro bị loại chi phí và bảo toàn quyền lợi hợp pháp.'},
    {'k': 'callout', 'title': '⚖ THƯỢNG TÔN PHÁP LUẬT', 't': 'Tuân thủ nghiêm ngặt các quy định về điều kiện chi phí được trừ, hóa đơn điện tử hợp pháp và thanh toán qua ngân hàng để triệt tiêu mọi rủi ro xử phạt.'},
    {'k': 'callout', 'title': '⚡ SỐ HÓA BỘ LỌC HÓA ĐƠN', 't': 'Hạ ngưỡng thanh toán xuống 5 triệu đồng đòi hỏi chuyển đổi số ngay trong quy trình kiểm soát mua hàng và tích hợp phần mềm kế toán tự động cảnh báo.'},
    {'k': 'callout', 'title': '📈 TỐI ƯU ƯU ĐÃI & DÒNG TIỀN', 't': 'Tận dụng triệt để chính sách miễn thuế DN siêu nhỏ, khấu trừ bổ sung R&D (200%), trích lập Quỹ KH&CN và ưu đãi thuế suất địa bàn để tái đầu tư mở rộng.'},
    {'k': 'p', 't': 'Thông điệp từ Ban Pháp chế – Cục Thuế: Ngành Thuế luôn đồng hành cùng cộng đồng doanh nghiệp với phương châm "Minh bạch – Tận tâm – Chuyên nghiệp". Người nộp thuế khi gặp vướng mắc hãy chủ động liên hệ cơ quan thuế quản lý trực tiếp để được giải đáp và hướng dẫn kịp thời!'},
    {'k': 'h3', 't': 'CHECKLIST 03 NHÓM GIẢI PHÁP QUẢN TRỊ CẤP BÁCH NĂM 2026'},
    {'k': 'p', 't': '1. Chủ động thiết lập bộ lọc giao dịch tự động trong bộ phận kế toán: Với việc hạ ngưỡng thanh toán không dùng tiền mặt xuống 5 triệu đồng, doanh nghiệp cần tích hợp phần mềm hóa đơn điện tử có khả năng cảnh báo giao dịch cộng gộp trong ngày vượt mức quy định. Bộ phận mua hàng phải thanh toán qua ngân hàng đối với mọi hóa đơn từ 5 triệu đồng trở lên để bảo toàn chi phí được trừ.'},
    {'k': 'p', 't': '2. Hoàn thiện cấu trúc hồ sơ chứng minh chi phí đặc thù: Doanh nghiệp áp dụng khấu trừ bổ sung chi phí R&D (tối đa 200%) hoặc trích lập Quỹ KH&CN phải có báo cáo nghiên cứu khả thi, hóa đơn thiết bị thí nghiệm và danh sách nhân sự dự án. Hồ sơ lưu trữ nội bộ để sẵn sàng khi thanh tra.'},
    {'k': 'p', 't': '3. Định vị chính xác địa bàn ưu đãi và phân bổ thu nhập dịch vụ: Tách bạch doanh thu phát sinh tại địa bàn thực hiện dự án và doanh thu ngoài địa bàn. Thiếu minh bạch khi phân bổ là lỗi phổ biến dẫn đến bị bác một phần ưu đãi khi quyết toán năm.'},
    {'k': 'callout', 'title': '💡 Lời khuyên thiết thực', 't': 'Doanh nghiệp nên chủ động rà soát định kỳ hàng quý bảng kê mua vào – bán ra, biên bản giao nhận hàng hóa/dịch vụ và chứng từ ủy nhiệm chi qua ngân hàng. Việc chuẩn bị hồ sơ song hành cùng quá trình vận hành sẽ giúp doanh nghiệp hoàn toàn tự tin và không bị động khi đón các đoàn thanh tra, kiểm tra quyết toán thuế.'}
]
outline.append({
    'id': 'loi_ket',
    'code': 'Lời kết',
    'title': 'Lời kết & Khuyến nghị quản trị thuế doanh nghiệp năm 2026',
    'shortTitle': 'Lời kết & Khuyến nghị quản trị thuế 2026',
    'chuong': 'Phần kết — Khuyến nghị & Phụ lục',
    'muc': '',
    'content': loi_ket_blocks
})
summaries_map['loi_ket'] = {
    'tldr': 'Tổng kết 03 trụ cột tuân thủ (thượng tôn pháp luật, số hóa bộ lọc hóa đơn từ 5 triệu, tối ưu ưu đãi & dòng tiền) và checklist 03 giải pháp quản trị cấp bách năm tài chính 2026.',
    'points': [
        'Thiết lập bộ lọc thanh toán không dùng tiền mặt cho hóa đơn từ 5 triệu đồng trở lên (kể cả cộng gộp trong ngày).',
        'Hoàn thiện hồ sơ chứng minh chi phí đặc thù (khấu trừ R&D 200%, trích lập Quỹ KH&CN).',
        'Tách bạch doanh thu theo địa bàn ưu đãi khi phân bổ thu nhập quyết toán năm.'
    ]
}

# Phụ lục I: Hệ thống văn bản Luật & Nghị định (khớp nguyên bản trang 42 PDF)
pl1_blocks = [
    {'k': 'h3', 't': '1. VĂN BẢN CẤP LUẬT (QUỐC HỘI BAN HÀNH) — 07 Văn bản Luật'},
    {'k': 'tbl', 'rows': [
        ['Văn bản', 'Nội dung trọng tâm', 'Câu hỏi áp dụng'],
        ['Luật Thuế Thu nhập doanh nghiệp số 14/2008/QH12 (và Luật 67/2025/QH15)', 'Văn bản cấp luật gốc điều chỉnh toàn diện về đối tượng nộp thuế, thu nhập chịu thuế, thu nhập miễn thuế và các điều kiện ưu đãi thuế TNDN.', 'Xuyên suốt: Câu 1, Câu 9, Câu 24, Câu 70, Câu 89'],
        ['Luật Quản lý thuế số 108/2025/QH15', 'Quy định hiện đại hóa quản lý thuế, chia sẻ dữ liệu số liên thông ngân hàng và hóa đơn điện tử tự động.', 'Câu 24, Câu 25, Câu 62'],
        ['Luật Quản lý thuế số 38/2019/QH14 & Luật số 56/2024/QH15', 'Luật nền tảng về đăng ký thuế, thời hạn kê khai, nộp thuế và cơ chế bù trừ tiền thuế nộp thừa.', 'Câu 6, Câu 62'],
        ['Luật Công nghệ cao số 21/2008/QH12', 'Quy định tiêu chuẩn dự án ứng dụng công nghệ cao, doanh nghiệp CNC được hưởng ưu đãi thuế suất 10%.', 'Câu 91'],
        ['Luật Khoa học & Công nghệ số 29/2013/QH13', 'Quy định tiêu chuẩn trích lập Quỹ phát triển KH&CN và dự án đổi mới sáng tạo được khấu trừ bổ sung chi phí R&D.', 'Câu 29, Câu 91'],
        ['Luật Thuế Giá trị gia tăng', 'Nguyên tắc xác định doanh thu tính thuế TNDN đối với phương pháp khấu trừ (chưa VAT) và trực tiếp (đã gồm VAT).', 'Câu 13, Câu 14, Câu 28'],
    ]},
    {'k': 'h3', 't': '2. VĂN BẢN CẤP NGHỊ ĐỊNH (CHÍNH PHỦ BAN HÀNH) — 08 Văn bản Nghị định'},
    {'k': 'tbl', 'rows': [
        ['Văn bản', 'Nội dung trọng tâm', 'Câu hỏi áp dụng'],
        ['Nghị định số 320/2025/NĐ-CP (ngày 15/12/2025)', 'VĂN BẢN NỀN TẢNG CỐT LÕI: Quy định chi tiết thi hành Luật Thuế TNDN (Biểu thuế suất quy mô doanh thu, điều kiện chi phí được trừ, miễn giảm ưu đãi).', 'Áp dụng xuyên suốt 100 câu'],
        ['Nghị định số 141/2026/NĐ-CP (ngày 29/4/2026)', 'Nâng ngưỡng miễn thuế DN siêu nhỏ lên 01 tỷ đồng từ 01/01/2026 và công thức tính thuế chuyển tiếp theo tháng.', 'Câu 1, Câu 2, Câu 3, Câu 4, Câu 5, Câu 6, Câu 7, Câu 8, Câu 78, Câu 100'],
        ['Nghị định số 132/2020/NĐ-CP (ngày 05/11/2020)', 'Quản lý thuế đối với doanh nghiệp có giao dịch liên kết và khống chế trần chi phí lãi vay không quá 30% EBITDA.', 'Câu 58, Câu 67, Câu 68, Câu 69'],
        ['Nghị định số 123/2020/NĐ-CP & Nghị định 70/2025/NĐ-CP', 'Quy định bắt buộc về hóa đơn điện tử hợp pháp, hóa đơn khởi tạo từ máy tính tiền và thời điểm xuất hóa đơn.', 'Câu 24, Câu 25, Câu 47'],
        ['Nghị định số 125/2020/NĐ-CP & Nghị định 310/2025/NĐ-CP', 'Quy định xử phạt vi phạm hành chính về thuế, hóa đơn, thời hiệu xử phạt và biện pháp khắc phục hậu quả.', 'Câu 25, Câu 47, Câu 62'],
        ['Nghị định số 126/2020/NĐ-CP (ngày 19/10/2020)', 'Quy định chi tiết Luật Quản lý thuế, thủ tục kê khai thuế TNDN tạm nộp hàng quý và quyết toán năm.', 'Câu 6, Câu 8, Câu 73, Câu 90'],
    ]}
]
outline.append({
    'id': 'pl_1',
    'code': 'Phụ lục I',
    'title': 'Phụ lục I. Hệ thống văn bản cấp Luật & Nghị định được trích dẫn',
    'shortTitle': 'Hệ thống văn bản Luật & Nghị định trích dẫn',
    'chuong': 'Phần kết — Khuyến nghị & Phụ lục',
    'muc': '',
    'content': pl1_blocks
})
summaries_map['pl_1'] = {
    'tldr': 'Danh mục đầy đủ 07 văn bản cấp Luật và 08 Nghị định được trích dẫn trong 100 tình huống nghiệp vụ thuế TNDN năm 2026.',
    'points': [
        'Cấp Luật: Luật Thuế TNDN, Luật Quản lý thuế (108/2025, 38/2019 & 56/2024), Luật Công nghệ cao, Luật KH&CN, Luật Thuế GTGT.',
        'Cấp Nghị định: NĐ 320/2025, NĐ 141/2026, NĐ 132/2020, NĐ 123/2020 & 70/2025, NĐ 125/2020 & 310/2025, NĐ 126/2020.'
    ]
}

# Phụ lục II: Ma trận đối chiếu 16 Điều khoản (khớp nguyên bản trang 43 PDF)
pl2_blocks = [
    {'k': 'p', 't': 'Bảng tra cứu đối chiếu trực tiếp 16 Điều khoản cốt lõi của Nghị định 320/2025/NĐ-CP & Nghị định 141/2026/NĐ-CP với 100 câu hỏi tình huống (nhấp trực tiếp vào từng số Câu để mở ngay nội dung):'},
    {'k': 'tbl', 'rows': [
        ['Điều khoản', 'Nội dung nghiệp vụ điều chỉnh', 'Câu hỏi áp dụng'],
        ['Điều 2', 'Người nộp thuế & tiêu chuẩn doanh nghiệp siêu nhỏ', 'Câu 1, Câu 2, Câu 3, Câu 4, Câu 5'],
        ['Điều 3', 'Các khoản thu nhập chịu thuế khác ngoài hoạt động SXKD', 'Câu 70, Câu 75'],
        ['Điều 4', 'Thu nhập được miễn thuế TNDN (bổ sung bởi NĐ 141/2026)', 'Câu 1, Câu 2, Câu 3, Câu 4, Câu 5, Câu 6, Câu 7, Câu 8, Câu 76, Câu 77, Câu 78, Câu 79, Câu 80, Câu 81, Câu 82, Câu 83, Câu 84, Câu 85, Câu 86, Câu 87, Câu 88'],
        ['Điều 6', 'Phương pháp xác định thu nhập tính thuế TNDN', 'Câu 71'],
        ['Điều 7', 'Nguyên tắc xác định lỗ và chuyển lỗ liên tục tối đa 5 năm', 'Câu 72, Câu 73'],
        ['Điều 8', 'Thời điểm và phương pháp xác định doanh thu tính thuế', 'Câu 13, Câu 14, Câu 15, Câu 16, Câu 17, Câu 18, Câu 19, Câu 20, Câu 21, Câu 22, Câu 23'],
        ['Điều 9', 'Các khoản chi được trừ khi xác định thu nhập chịu thuế', 'Câu 24, Câu 25, Câu 26, Câu 27, Câu 31, Câu 32, Câu 33, Câu 34, Câu 35, Câu 36, Câu 37, Câu 38, Câu 39, Câu 40, Câu 41, Câu 42, Câu 43, Câu 44, Câu 45, Câu 46'],
        ['Điều 10', 'Các khoản chi không được trừ & giới hạn khống chế chi phí', 'Câu 47, Câu 48, Câu 49, Câu 50, Câu 51, Câu 52, Câu 53, Câu 54, Câu 55, Câu 56, Câu 57, Câu 58, Câu 59, Câu 60, Câu 61, Câu 62, Câu 63, Câu 64, Câu 65, Câu 66, Câu 67, Câu 68, Câu 69'],
        ['Điều 11', 'Thuế suất thuế TNDN theo quy mô doanh thu (15%, 17%, 20%)', 'Câu 9, Câu 10, Câu 11, Câu 12'],
        ['Điều 12', 'Phương pháp tính thuế & xử lý thuế nộp ở nước ngoài', 'Câu 90'],
        ['Điều 14', 'Xử lý thu nhập từ chuyển nhượng, sáp nhập, giải thể doanh nghiệp', 'Câu 74'],
        ['Điều 17', 'Ưu đãi thuế đối với phát triển khoa học, công nghệ & R&D', 'Câu 29'],
        ['Điều 19', 'Thuế suất ưu đãi 10%, 17% có thời hạn và suốt thời gian thực hiện', 'Câu 91, Câu 92, Câu 93, Câu 100'],
        ['Điều 20', 'Miễn thuế, giảm thuế có thời hạn (Miễn 4 giảm 9, miễn 2 giảm 4)', 'Câu 28, Câu 94, Câu 95, Câu 96'],
        ['Điều 22', 'Thủ tục và hồ sơ thực hiện ưu đãi thuế TNDN', 'Câu 30'],
        ['Điều 23', 'Nguyên tắc và điều kiện áp dụng ưu đãi thuế TNDN', 'Câu 89, Câu 97, Câu 98, Câu 99'],
    ]}
]
outline.append({
    'id': 'pl_2',
    'code': 'Phụ lục II',
    'title': 'Phụ lục II. Ma trận đối chiếu 16 Điều khoản NĐ 320/2025 & NĐ 141/2026',
    'shortTitle': 'Ma trận đối chiếu điều khoản NĐ 320 & NĐ 141',
    'chuong': 'Phần kết — Khuyến nghị & Phụ lục',
    'muc': '',
    'content': pl2_blocks
})
summaries_map['pl_2'] = {
    'tldr': 'Ma trận đối chiếu trực tiếp 16 Điều khoản cốt lõi của Nghị định 320/2025/NĐ-CP & Nghị định 141/2026/NĐ-CP với toàn bộ 100 câu hỏi tình huống (có liên kết nhảy nhanh đến từng Câu).',
    'points': [
        'Điều 2 & Điều 4: Miễn thuế DN siêu nhỏ (≤ 1 tỷ) và lĩnh vực xanh, an sinh xã hội.',
        'Điều 8, 9, 10: Thời điểm doanh thu, chi phí được trừ (R&D 200%, ngưỡng 5 triệu) và chi phí không được trừ.',
        'Điều 11, 12, 17, 19–23: Thuế suất theo quy mô, thuế nộp ở nước ngoài và ưu đãi thuế TNDN.'
    ]
}

# Lược đồ kiểm soát rủi ro & Cổng tra cứu (khớp nguyên bản trang 44–45 PDF)
luoc_do_blocks = [
    {'k': 'h3', 't': '🔄 QUY TRÌNH 4 BƯỚC RÀ SOÁT NGHĨA VỤ THUẾ TNDN TRƯỚC KHI KHÓA SỔ'},
    {'k': 'callout', 'title': '01. Bước 1 — Rà soát thanh toán không dùng tiền mặt', 't': 'Kiểm tra toàn bộ hóa đơn từ 5 triệu đồng trở lên trong kỳ. Đảm bảo 100% có ủy nhiệm chi hoặc chứng từ chuyển khoản hợp lệ từ tài khoản công ty.'},
    {'k': 'callout', 'title': '02. Bước 2 — Kiểm soát các khoản chi khống chế', 't': 'Đối chiếu chi phí phúc lợi không vượt quá 01 tháng lương bình quân thực tế; trang phục không quá 5 triệu đồng/người; trần lãi vay giao dịch liên kết dưới 30% EBITDA.'},
    {'k': 'callout', 'title': '03. Bước 3 — Chuẩn hóa hồ sơ ưu đãi & chi phí R&D', 't': 'Tập hợp thuyết minh dự án nghiên cứu, hóa đơn thiết bị thí nghiệm cho khoản khấu trừ bổ sung 200% và chứng từ dự án tại địa bàn ưu đãi thuế.'},
    {'k': 'callout', 'title': '04. Bước 4 — Quyết toán và chuyển lỗ đúng quy định', 't': 'Lập phụ lục chuyển lỗ theo mẫu quy định, chuyển lỗ liên tục tối đa 5 năm và đối chiếu số thuế tạm nộp 4 quý (đạt tối thiểu 80% số quyết toán năm).'},
    {'k': 'h3', 't': '🌐 HỆ THỐNG CỔNG THÔNG TIN ĐIỆN TỬ CHÍNH THỨC CỦA CHÍNH PHỦ & NGÀNH THUẾ'},
    {'k': 'link', 'label': '🏛 Cổng TTĐT Chính phủ (Văn bản QPPL) — vanban.chinhphu.vn', 'url': 'https://vanban.chinhphu.vn', 'desc': 'Cơ sở dữ liệu quốc gia về văn bản quy phạm pháp luật và hướng dẫn chi tiết Nghị định 141/2026/NĐ-CP.'},
    {'k': 'link', 'label': '💻 Cổng Dịch vụ Thuế Điện tử Doanh nghiệp — thuedientu.gdt.gov.vn', 'url': 'https://thuedientu.gdt.gov.vn', 'desc': 'Hệ thống nộp tờ khai thuế TNDN, nộp thuế điện tử và tra cứu thông báo giải quyết nghĩa vụ thuế 24/7.'},
    {'k': 'link', 'label': '🌐 Cổng Thông tin điện tử Cục Thuế — gdt.gov.vn', 'url': 'https://www.gdt.gov.vn', 'desc': 'Tra cứu văn bản hướng dẫn giải đáp nghiệp vụ thuế, danh bạ cơ quan thuế và hỗ trợ người nộp thuế.'},
    {'k': 'basis', 't': 'Tổng đài hỗ trợ Người nộp thuế: 1800 1567 / (024) 39712555 • Ấn phẩm phổ biến pháp luật thuế doanh nghiệp năm 2026 (ISBN: 978-604-88-2026-8) — Cục Thuế, Bộ Tài chính.'}
]
outline.append({
    'id': 'luoc_do',
    'code': 'Lược đồ rủi ro',
    'title': 'Lược đồ kiểm soát rủi ro & Cổng tra cứu điện tử quốc gia',
    'shortTitle': 'Lược đồ kiểm soát rủi ro & Cổng tra cứu quốc gia',
    'chuong': 'Phần kết — Khuyến nghị & Phụ lục',
    'muc': '',
    'content': luoc_do_blocks
})
summaries_map['luoc_do'] = {
    'tldr': 'Quy trình 04 bước kiểm soát rủi ro thuế TNDN trước kỳ quyết toán (thanh toán không tiền mặt 5 triệu, chi phí khống chế, hồ sơ R&D 200%, chuyển lỗ & tạm nộp 80%) cùng các cổng tra cứu chính thức.',
    'points': [
        'Bước 1: Kiểm tra 100% hóa đơn từ 5 triệu đồng trở lên có chứng từ thanh toán qua ngân hàng.',
        'Bước 2: Kiểm soát phúc lợi ≤ 1 tháng lương, trang phục ≤ 5 triệu/người, lãi vay GDLK ≤ 30% EBITDA.',
        'Bước 3 & 4: Chuẩn hóa hồ sơ R&D 200%/ưu đãi địa bàn, chuyển lỗ tối đa 5 năm và tạm nộp 4 quý ≥ 80%.'
    ]
}

print(f"Built outline with {len(outline)} items (9 chapters + 100 questions + 4 appendices).")

# 3. Sinh HTML từ template gốc có bổ sung style & renderContent cho Sổ tay
# (giữ nguyên toàn bộ mỏ neo id="tab-main", s-main, s-home, function show(, initHash để
#  build-legal-crossrefs.py và build-legal-summaries.py chạy idempotent 100%)
spec = importlib.util.spec_from_file_location('dtl', os.path.join(ROOT, 'scripts', 'docx-to-legal.py'))
dtl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dtl)
TEMPLATE = dtl.TEMPLATE

EXTRA_CSS = """
.at{font-size:19px;font-weight:800;color:#0f172a;line-height:1.45;margin:0 0 14px}
.st-h3{font-size:15px;font-weight:800;color:#1e3a8a;margin:18px 0 8px;padding-bottom:4px;border-bottom:1px solid var(--bd)}
.st-ans{background:#f0fdf4;border:1px solid #bbf7d0;border-left:4px solid #059669;border-radius:0 10px 10px 0;padding:14px 16px;margin:10px 0 14px}
.st-ans-lbl{display:inline-block;background:linear-gradient(90deg,#059669,#0284c7);color:#ffffff;font-size:12.5px;font-weight:800;letter-spacing:.6px;padding:4px 12px;border-radius:6px;text-transform:uppercase;margin-bottom:10px;box-shadow:0 2px 6px rgba(5,150,105,.2)}
.st-ans p{margin:0 0 8px;color:#0f172a;line-height:1.75}.st-ans p:last-child{margin-bottom:0}
.st-verdict{font-weight:800;color:#065f46}
.st-basis{background:#eff6ff;border:1px solid #bfdbfe;border-radius:9px;padding:10px 14px;margin:10px 0;font-size:13.5px;color:#1e3a8a}
.st-callout{background:#fff;border:1px solid var(--bd);border-left:4px solid #0ea5e9;border-radius:8px;padding:10px 14px;margin:10px 0}
.st-callout-t{font-weight:700;color:#0f172a;margin-bottom:4px}
.st-ext{color:#1d4ed8;font-weight:600;text-decoration:none}.st-ext:hover{text-decoration:underline}
.st-qlink{display:inline-block;color:#1e40af;background:#eff6ff;border:1px solid #bfdbfe;border-radius:6px;padding:1px 7px;margin:2px 3px 2px 0;font-size:12px;font-weight:600;cursor:pointer;text-decoration:none}
.st-qlink:hover{background:#dbeafe}
.sum-art .sum-code{font-weight:800;color:#1e40af}
.sum-art .sum-title{font-weight:700;color:#0f172a}
div[id^="sum-st_"] .sum-tldr::before{content:"TRẢ LỜI";display:inline-block;background:linear-gradient(90deg,#059669,#0284c7);color:#ffffff;font-weight:800;font-size:11px;letter-spacing:.5px;padding:2px 8px;border-radius:5px;margin-right:8px;vertical-align:1px}
"""

CUSTOM_RENDER = r"""function linkCau(html){
  return String(html).replace(/Câu\s+(\d+)\b/g,function(m,n){
    return '<a class="st-qlink" onclick="show(\'st_'+n+'\');return false">'+m+'</a>';
  });
}
function fmtAns(ln){
  var x=fmtPara(ln);
  return x.replace(/^(•\s*)([^.\n<]{3,90}\.)/,function(m,p,v){
    return v===v.toUpperCase()?p+'<strong class="st-verdict">'+v+'</strong>':m;
  });
}
function renderContent(content,q){
  var h='';
  (content||[]).forEach(function(b){
    if(b.k==='tbl'){
      h+='<table class="ct">';
      (b.rows||[]).forEach(function(r,ri){
        h+='<tr>';
        r.forEach(function(c,ci){
          var tag=ri===0?'th':'td';
          var cell=e(c).replace(/\n/g,'<br>');
          if(ri>0&&ci===2)cell=linkCau(cell);
          h+='<'+tag+'>'+cell+'</'+tag+'>';
        });
        h+='</tr>';
      });
      h+='</table>';
    } else if(b.k==='h3'){
      h+='<h3 class="st-h3">'+e(b.t||'')+'</h3>';
    } else if(b.k==='ans'){
      h+='<div class="st-ans"><div class="st-ans-lbl">TRẢ LỜI</div>';
      (b.lines||[]).forEach(function(ln){h+='<p>'+fmtAns(ln)+'</p>';});
      h+='</div>';
    } else if(b.k==='basis'){
      h+='<div class="st-basis"><strong>⚖ Căn cứ pháp lý:</strong> '+e(b.t||'')+'</div>';
    } else if(b.k==='callout'){
      h+='<div class="st-callout"><div class="st-callout-t">'+e(b.title||'')+'</div><div>'+e(b.t||'')+'</div></div>';
    } else if(b.k==='link'){
      h+='<div class="st-callout"><a class="st-ext" href="'+e(b.url||'#')+'" target="_blank" rel="noopener">'+e(b.label||'')+' ↗</a><div style="margin-top:4px;color:#475569">'+e(b.desc||'')+'</div></div>';
    } else {
      h+='<p>'+fmtPara(b.t||'')+'</p>';
    }
  });
  return h;
}"""

OLD_RENDER = r"""function renderContent(content,q){
  var h='';
  (content||[]).forEach(function(b){
    if(b.k==='tbl'){
      h+='<table class="ct">';
      (b.rows||[]).forEach(function(r,ri){
        h+='<tr>';
        r.forEach(function(c){var tag=ri===0?'th':'td';h+='<'+tag+'>'+e(c).replace(/\n/g,'<br>')+'</'+tag+'>';});
        h+='</tr>';
      });
      h+='</table>';
    } else {
      h+='<p>'+fmtPara(b.t||'')+'</p>';
    }
  });
  return h;
}"""

OLD_HAY = "var hay=((a.title||'')+' '+(a.content||[]).map(function(b){return b.t||''}).join(' ')).toLowerCase();"
NEW_HAY = "var hay=((a.code||'')+' '+(a.title||'')+' '+(a.content||[]).map(function(b){return (b.t||'')+' '+(b.title||'')+' '+((b.lines||[]).join(' '))+' '+((b.rows||[]).map(function(r){return r.join(' ')}).join(' '))}).join(' ')).toLowerCase();"
assert OLD_RENDER in TEMPLATE, "OLD_RENDER not found in docx-to-legal TEMPLATE"
assert OLD_HAY in TEMPLATE, "OLD_HAY not found in docx-to-legal TEMPLATE"
CUSTOM_TMPL = (TEMPLATE
               .replace('</style>', EXTRA_CSS + '</style>', 1)
               .replace(OLD_RENDER, CUSTOM_RENDER, 1)
               .replace(OLD_HAY, NEW_HAY, 1))

meta = {
    'title': 'Sổ tay Thuế điện tử TNDN 2026 — 100 tình huống theo NĐ 320/2025 & NĐ 141/2026',
    'shortCode': 'Sổ tay TNDN 2026',
    'subtitle': '100 tình huống thực thi thuế TNDN theo NĐ 320/2025 & NĐ 141/2026',
    'slug': 'so-tay-tndn-2026',
    'effectiveDate': '01/01/2026',
    'scope': 'Tra cứu toàn diện 100 tình huống nghiệp vụ thuế TNDN theo Nghị định số 320/2025/NĐ-CP và Nghị định số 141/2026/NĐ-CP do Bộ Tài chính – Cục Thuế / Ban Pháp chế biên soạn.',
    'description': '100 tình huống thực thi thuế TNDN theo NĐ 320/2025 & NĐ 141/2026',
    'related': ['NĐ 320/2025/NĐ-CP', 'NĐ 141/2026/NĐ-CP', 'Luật 67/2025/QH15', 'Luật 33/2026/QH16', 'Luật QLT 108/2025']
}

payload = {'meta': meta, 'outline': outline}
data_json = json.dumps(payload, ensure_ascii=False, separators=(',', ':'))

html = (CUSTOM_TMPL.replace('__SHORT__', htmllib.escape(meta['shortCode']))
                   .replace('__SUB__', htmllib.escape(meta['subtitle']))
                   .replace('__FORMS_TAB__', '')
                   .replace('__FORMS_SEC__', '')
                   .replace('__FORMS_JS__', '')
                   .replace('__DATA__', data_json))

os.makedirs(OUT_DIR, exist_ok=True)
out_html_path = os.path.join(OUT_DIR, 'index.html')
with open(out_html_path, 'w', encoding='utf-8') as f:
    f.write(html)
print(f"Written HTML to: {out_html_path} ({len(html)} bytes)")

# 4. Cập nhật summaries.json
with open(SUMMARIES_FILE, 'r', encoding='utf-8') as f:
    all_summaries = json.load(f)
all_summaries['so-tay-tndn-2026'] = summaries_map
with open(SUMMARIES_FILE, 'w', encoding='utf-8') as f:
    json.dump(all_summaries, f, ensure_ascii=False, indent=2)
print(f"Updated summaries.json with {len(summaries_map)} items for so-tay-tndn-2026.")

# 5. Cập nhật cross-refs.json
with open(CROSSREFS_FILE, 'r', encoding='utf-8') as f:
    all_crossrefs = json.load(f)
all_crossrefs['so-tay-tndn-2026'] = so_tay_refs
with open(CROSSREFS_FILE, 'w', encoding='utf-8') as f:
    json.dump(all_crossrefs, f, ensure_ascii=False, indent=2)
print(f"Updated cross-refs.json with {len(so_tay_refs)} keyed entries for so-tay-tndn-2026.")

print("Done building so-tay-tndn-2026.")
