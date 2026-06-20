from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from app.core.settings import settings
from app.models.travel import DailyPlan, RouteStep, TravelPlan


@dataclass(slots=True)
class TextBlock:
    text: str
    style: str = "body"
    indent: int = 0
    spacing_before: int = 0


class PDFExportService:
    def __init__(self) -> None:
        self.output_dir = Path(settings.pdf_output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.page_width = 1240
        self.page_height = 1754
        self.left_margin = 90
        self.right_margin = 90
        self.top_margin = 90
        self.bottom_margin = 90

        font_path = self._resolve_font_path()
        self.title_font = ImageFont.truetype(str(font_path), 34)
        self.section_font = ImageFont.truetype(str(font_path), 25)
        self.body_font = ImageFont.truetype(str(font_path), 20)
        self.small_font = ImageFont.truetype(str(font_path), 18)

        self.text_color = (32, 41, 55)
        self.muted_color = (77, 91, 110)
        self.background = (255, 255, 255)

    def export_plan(self, plan: TravelPlan) -> str:
        file_path = self.output_dir / f"{plan.plan_id}.pdf"
        blocks = self._build_blocks(plan)
        pages = self._render_pages(blocks)
        pages[0].save(
            str(file_path),
            "PDF",
            resolution=150.0,
            save_all=True,
            append_images=pages[1:],
        )
        return str(file_path)

    def _resolve_font_path(self) -> Path:
        candidates = [
            Path("C:/Windows/Fonts/msyh.ttc"),
            Path("C:/Windows/Fonts/simhei.ttf"),
            Path("C:/Windows/Fonts/simsun.ttc"),
        ]
        for path in candidates:
            if path.exists():
                return path
        raise FileNotFoundError("No usable Chinese font found for PDF export.")

    def _build_blocks(self, plan: TravelPlan) -> list[TextBlock]:
        blocks: list[TextBlock] = [
            TextBlock(f"旅游计划：{self._clean_text(plan.plan_type, '行程安排')}", style="title"),
            TextBlock("基础信息", style="section", spacing_before=12),
            TextBlock(f"出发地：{self._clean_text(plan.origin)}"),
            TextBlock(f"目的地：{self._clean_text(plan.destination)}"),
            TextBlock(f"出发日期：{self._clean_text(plan.departure_date)}"),
            TextBlock(f"天数：{plan.days} 天"),
            TextBlock(f"预算：{self._format_budget(plan.budget)}"),
        ]

        if plan.preferences:
            blocks.append(TextBlock(f"偏好：{' / '.join(self._clean_text(item) for item in plan.preferences)}"))

        if plan.summary:
            blocks.extend(
                [
                    TextBlock("方案概览", style="section", spacing_before=14),
                    TextBlock(self._clean_text(plan.summary)),
                ]
            )

        if plan.recommend_reason:
            blocks.extend(
                [
                    TextBlock("推荐理由", style="section", spacing_before=14),
                    TextBlock(self._clean_text(plan.recommend_reason)),
                ]
            )

        if plan.transport_option:
            transport = plan.transport_option
            blocks.extend(
                [
                    TextBlock("去程交通", style="section", spacing_before=14),
                    TextBlock(f"车次：{self._clean_text(transport.train_code, '未提供')}", indent=24),
                    TextBlock(
                        f"区间：{self._clean_text(transport.from_name)} → {self._clean_text(transport.to_name)}",
                        indent=24,
                    ),
                    TextBlock(
                        f"时间：{self._clean_text(transport.departure_time, '未提供')} → {self._clean_text(transport.arrival_time, '未提供')}",
                        indent=24,
                    ),
                    TextBlock(f"历时：{self._format_duration(transport.duration_minutes)}", indent=24),
                    TextBlock(
                        f"票价：{self._format_price_text(transport.price.amount if transport.price else None, transport.price.description if transport.price else None)}",
                        indent=24,
                    ),
                ]
            )
            if transport.summary:
                blocks.append(TextBlock(f"补充说明：{self._clean_text(transport.summary)}", indent=24))

        if plan.weather_info:
            blocks.extend(
                [
                    TextBlock("天气参考", style="section", spacing_before=14),
                    TextBlock(self._clean_text(plan.weather_info)),
                ]
            )

        if plan.hotel_options:
            blocks.append(TextBlock("酒店建议", style="section", spacing_before=14))
            for hotel in plan.hotel_options[:3]:
                price_text = self._format_price_text(
                    hotel.price_per_night.amount if hotel.price_per_night else None,
                    hotel.price_per_night.description if hotel.price_per_night else None,
                )
                parts = [self._clean_text(hotel.name)]
                if hotel.star_rating:
                    parts.append(self._clean_text(hotel.star_rating))
                if price_text != "未提供":
                    parts.append(price_text)
                if hotel.address:
                    parts.append(self._clean_text(hotel.address))
                blocks.append(TextBlock(f"• {' · '.join(parts)}", indent=12))

        for daily in plan.daily_plans:
            blocks.extend(self._build_daily_blocks(daily))

        return blocks

    def _build_daily_blocks(self, daily: DailyPlan) -> list[TextBlock]:
        blocks: list[TextBlock] = [
            TextBlock(
                f"Day {daily.day_index} · {self._clean_text(daily.date)} · {self._clean_text(daily.theme, '每日安排')}",
                style="section",
                spacing_before=16,
            )
        ]

        if daily.day_summary:
            blocks.append(TextBlock(self._clean_text(daily.day_summary)))
        if daily.area_hint:
            blocks.append(TextBlock(f"区域建议：{self._clean_text(daily.area_hint)}"))
        if daily.weather_summary:
            blocks.append(TextBlock(f"天气提示：{self._clean_text(daily.weather_summary)}"))
        if daily.pois:
            poi_names = "、".join(self._clean_text(poi.name) for poi in daily.pois)
            blocks.append(TextBlock(f"景点：{poi_names}"))

        for label, items in (
            ("上午", daily.morning_plan[:3]),
            ("下午", daily.afternoon_plan[:3]),
            ("晚上", daily.evening_plan[:3]),
        ):
            if items:
                blocks.append(TextBlock(f"{label}：{self._join_cleaned(items)}", indent=12))

        if daily.meal_plan:
            blocks.append(TextBlock(f"餐饮：{self._join_cleaned(daily.meal_plan[:4])}", indent=12))
        if daily.transport_advice:
            blocks.append(TextBlock(f"出行提醒：{self._clean_text(daily.transport_advice)}", indent=12))
        if daily.tips:
            blocks.append(TextBlock(f"注意事项：{self._join_cleaned(daily.tips[:4])}", indent=12))
        if daily.route_steps:
            blocks.append(TextBlock("当日路线", style="body", spacing_before=8))
            for step in daily.route_steps[:5]:
                blocks.append(TextBlock(f"• {self._format_route_step(step)}", indent=24))

        return blocks

    def _render_pages(self, blocks: list[TextBlock]) -> list[Image.Image]:
        pages: list[Image.Image] = []
        page, draw = self._new_page()
        y = self.top_margin

        for block in blocks:
            font = self._font_for_style(block.style)
            line_height = self._line_height_for_style(block.style)
            color = self.muted_color if block.style == "small" else self.text_color
            y += block.spacing_before

            wrapped = self._wrap_text(
                draw,
                block.text,
                font,
                self.page_width - self.left_margin - self.right_margin - block.indent,
            )
            required_height = max(line_height, line_height * len(wrapped)) + 6
            if y + required_height > self.page_height - self.bottom_margin:
                pages.append(page)
                page, draw = self._new_page()
                y = self.top_margin

            for line in wrapped:
                draw.text((self.left_margin + block.indent, y), line, font=font, fill=color)
                y += line_height

        pages.append(page)
        return pages

    def _new_page(self) -> tuple[Image.Image, ImageDraw.ImageDraw]:
        page = Image.new("RGB", (self.page_width, self.page_height), self.background)
        return page, ImageDraw.Draw(page)

    def _font_for_style(self, style: str) -> ImageFont.FreeTypeFont:
        if style == "title":
            return self.title_font
        if style == "section":
            return self.section_font
        if style == "small":
            return self.small_font
        return self.body_font

    @staticmethod
    def _line_height_for_style(style: str) -> int:
        if style == "title":
            return 48
        if style == "section":
            return 38
        if style == "small":
            return 28
        return 32

    def _wrap_text(
        self,
        draw: ImageDraw.ImageDraw,
        text: str,
        font: ImageFont.FreeTypeFont,
        max_width: int,
    ) -> list[str]:
        cleaned = self._clean_text(text)
        if not cleaned:
            return [""]

        lines: list[str] = []
        current = ""
        for char in cleaned:
            candidate = f"{current}{char}"
            if current and draw.textlength(candidate, font=font) > max_width:
                lines.append(current)
                current = char
            else:
                current = candidate
        if current:
            lines.append(current)
        return lines or [cleaned]

    @classmethod
    def _clean_text(cls, text: str | None, fallback: str = "") -> str:
        if text is None:
            return fallback

        cleaned = str(text).replace("**", "").replace("`", "").replace("\r", " ").replace("\n", " ")
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        if not cleaned:
            return fallback

        replacements = {
            "不要再塞": "不建议再安排",
            "建议预留更完整的停留时间": "建议预留更充足的停留时间",
            "交通方式待补充": "交通方式待确认",
            "待补充": "待确认",
            "暂未提供": "未提供",
            "暂无提供": "未提供",
            "按真实交通结果完成出发与抵达": "根据车次时间完成出发和抵达",
            "当前未查到可确认景点，上午以自由活动或休整为主": "上午以自由活动、休整或周边散步为主",
            "当前未查到可确认景点，下午不展示具体景点安排": "下午不额外安排固定景点，可按实际状态自由调整",
            "当前未查到可确认景点": "暂未安排具体景点",
            "自由活动与机动安排": "自由活动与弹性时间",
            "交通接驳与机动安排": "交通接驳与弹性时间",
            "机动安排": "弹性时间",
            "灵活机动安排": "灵活安排",
        }
        for source, target in replacements.items():
            cleaned = cleaned.replace(source, target)

        cleaned = re.sub(r"(。|；|!|！|\?|？){2,}", "。", cleaned)
        cleaned = cleaned.replace("。；", "。").replace("；。", "。")
        cleaned = cleaned.replace("，，", "，").replace("；；", "；").replace("。。", "。")
        cleaned = re.sub(r"\s*([，。；：])\s*", r"\1", cleaned)
        cleaned = re.sub(r"^[；;，,、。:\-·\s]+", "", cleaned)
        cleaned = re.sub(r"[；;，,、。:\-·\s]+$", "", cleaned)
        return cleaned or fallback

    def _join_cleaned(self, items: list[str]) -> str:
        cleaned_items = [
            self._clean_text(item).rstrip("；;，,、。 ")
            for item in items
            if self._clean_text(item)
        ]
        return "；".join(item for item in cleaned_items if item) or "未提供"

    @staticmethod
    def _format_budget(amount: float | None) -> str:
        if amount is None:
            return "未指定"
        return f"{amount:.0f} 元"

    @staticmethod
    def _format_duration(minutes: int | None) -> str:
        if minutes is None:
            return "未提供"
        hours, remain = divmod(minutes, 60)
        if hours and remain:
            return f"{hours} 小时 {remain} 分钟"
        if hours:
            return f"{hours} 小时"
        return f"{remain} 分钟"

    @staticmethod
    def _format_price_text(amount: float | None, description: str | None) -> str:
        if amount is not None and description:
            return f"{description}（约 {amount:.0f} 元）"
        if amount is not None:
            return f"{amount:.0f} 元"
        if description:
            return description
        return "未提供"

    def _format_route_step(self, step: RouteStep) -> str:
        parts = [f"{self._clean_text(step.from_place)} → {self._clean_text(step.to_place)}"]
        if step.transport_mode:
            parts.append(self._clean_text(step.transport_mode))
        if step.duration_minutes is not None:
            parts.append(self._format_duration(step.duration_minutes))
        if step.distance_meters is not None:
            parts.append(f"约 {round(step.distance_meters / 1000, 1)} km")
        if step.instruction:
            parts.append(self._clean_text(step.instruction))
        return " · ".join(parts)
