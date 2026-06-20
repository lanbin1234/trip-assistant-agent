from __future__ import annotations

import ast
import json
import re
from datetime import datetime, timedelta
from typing import Any

from app.models.travel import FoodInfo, GeoPoint, HotelInfo, PoiInfo, PriceInfo, TransportOption


SEAT_PRIORITY = ["二等座", "一等座", "商务座", "特等座", "优选一等座", "无座", "动卧", "一等卧"]


def _safe_float(value: Any) -> float | None:
    try:
        if value in (None, ""):
            return None
        return float(value)
    except Exception:
        return None


def _safe_int(value: Any) -> int | None:
    try:
        if value in (None, ""):
            return None
        return int(value)
    except Exception:
        return None


def _extract_json(text: str) -> Any | None:
    try:
        return json.loads(text)
    except Exception:
        pass

    try:
        return ast.literal_eval(text)
    except Exception:
        pass

    match = re.search(r"(\{.*\}|\[.*\])", text, re.S)
    if not match:
        return None

    try:
        return json.loads(match.group(1))
    except Exception:
        pass

    try:
        return ast.literal_eval(match.group(1))
    except Exception:
        return None


def parse_station_codes(text: str) -> dict[str, dict[str, str]]:
    data = _extract_json(text)
    return data if isinstance(data, dict) else {}


def pick_station_code(station_map: dict[str, dict[str, str]], city_name: str, preferred_names: list[str]) -> str | None:
    for preferred in preferred_names:
        record = station_map.get(preferred)
        if record and record.get("station_code"):
            return record["station_code"]

    city_record = station_map.get(city_name)
    if city_record and city_record.get("station_code"):
        return city_record["station_code"]

    for record in station_map.values():
        station_name = record.get("station_name", "")
        if city_name and station_name.startswith(city_name) and record.get("station_code"):
            return record["station_code"]
    return None


def parse_ticket_list(text: str) -> list[dict[str, Any]]:
    data = _extract_json(text)
    if isinstance(data, list):
        return [row for row in data if isinstance(row, dict)]
    return parse_ticket_text_rows(text)


def parse_ticket_text_rows(text: str) -> list[dict[str, Any]]:
    cleaned = (text or "").replace("\r", "")
    if not cleaned.strip():
        return []

    lines = [line.strip() for line in cleaned.splitlines() if line.strip()]
    rows: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None

    train_line_pattern = re.compile(
        r"^(?P<code>[A-Z]\d+)\s+"
        r"(?P<from>.+?)\(telecode:[^)]+\)\s*->\s*"
        r"(?P<to>.+?)\(telecode:[^)]+\)\s+"
        r"(?P<start>\d{2}:\d{2})\s*->\s*(?P<arrive>\d{2}:\d{2})\s+"
        r"历时[:：]\s*(?P<duration>\d{2}:\d{2})$"
    )
    seat_pattern = re.compile(r"^-\s*(?P<seat>[^:：]+)[:：]\s*(?P<count>.+?)\s+(?P<price>\d+(?:\.\d+)?)元$")

    for line in lines:
        if line.startswith("车次|"):
            continue

        train_match = train_line_pattern.match(line)
        if train_match:
            current = {
                "start_train_code": train_match.group("code"),
                "from_station": train_match.group("from").strip(),
                "to_station": train_match.group("to").strip(),
                "start_time": train_match.group("start"),
                "arrive_time": train_match.group("arrive"),
                "lishi": train_match.group("duration"),
                "prices": [],
            }
            rows.append(current)
            continue

        if current is None:
            continue

        seat_match = seat_pattern.match(line)
        if seat_match:
            current["prices"].append(
                {
                    "seat_name": seat_match.group("seat").strip(),
                    "num": seat_match.group("count").strip(),
                    "price": seat_match.group("price").strip(),
                }
            )

    return rows


def parse_transport_options(ticket_rows: list[dict[str, Any]]) -> list[TransportOption]:
    options: list[TransportOption] = []
    for row in ticket_rows:
        prices = row.get("prices") or []
        best_price = None
        best_desc = None
        for seat_name in SEAT_PRIORITY:
            matched = next((item for item in prices if item.get("seat_name") == seat_name), None)
            if matched is None:
                continue
            amount = _safe_float(matched.get("price"))
            if amount is None:
                continue
            best_price = amount
            best_desc = f"{seat_name} {matched.get('num') or ''}".strip()
            break

        if best_price is None:
            first_price = next((item for item in prices if _safe_float(item.get("price")) is not None), None)
            if first_price is not None:
                best_price = _safe_float(first_price.get("price"))
                best_desc = f"{first_price.get('seat_name') or ''} {first_price.get('num') or ''}".strip() or None

        duration_minutes = _duration_minutes_from_text(row.get("lishi"))

        options.append(
            TransportOption(
                transport_type="train",
                from_name=row.get("from_station", ""),
                to_name=row.get("to_station", ""),
                departure_time=row.get("start_time"),
                arrival_time=row.get("arrive_time"),
                duration_minutes=duration_minutes,
                price=PriceInfo(amount=best_price, currency="CNY", description=best_desc) if best_price is not None else None,
                transfer_count=0,
                train_code=row.get("start_train_code"),
                summary=f"{row.get('start_train_code', '')} {row.get('lishi', '')}".strip() or None,
            )
        )

    options.sort(
        key=lambda item: (
            item.duration_minutes if item.duration_minutes is not None else 10**9,
            item.price.amount if item.price and item.price.amount is not None else 10**9,
        )
    )
    return options[:5]


def parse_interline_transport_options(text: str) -> list[TransportOption]:
    data = _extract_json(text)
    rows: list[Any]
    if isinstance(data, list):
        rows = data
    elif isinstance(data, dict):
        rows = []
        for key in ("data", "results", "items", "routes", "list", "interlines"):
            value = data.get(key)
            if isinstance(value, list):
                rows = value
                break
        if not rows:
            rows = [data]
    else:
        rows = []

    options: list[TransportOption] = []
    for row in rows:
        if not isinstance(row, dict):
            continue

        segments = _extract_interline_segments(row)
        if not segments:
            continue

        first = segments[0]
        last = segments[-1]
        departure_time = _pick_segment_value(first, "start_time", "departure_time", "from_time")
        arrival_time = _pick_segment_value(last, "arrive_time", "arrival_time", "to_time")
        from_name = _pick_segment_value(first, "from_station", "fromStation", "from_station_name") or ""
        to_name = _pick_segment_value(last, "to_station", "toStation", "to_station_name") or ""
        train_codes = [
            _pick_segment_value(item, "start_train_code", "train_code", "code")
            for item in segments
            if _pick_segment_value(item, "start_train_code", "train_code", "code")
        ]
        transfer_count = max(0, len(segments) - 1)

        duration_minutes = _duration_minutes_from_text(
            _pick_segment_value(row, "lishi", "duration", "total_duration", "time_cost")
        )
        if duration_minutes is None:
            duration_minutes = _duration_minutes_from_times(departure_time, arrival_time)

        total_price = _extract_total_price(row)
        if total_price is None:
            segment_prices = [_extract_total_price(item) for item in segments]
            known_prices = [price for price in segment_prices if price is not None]
            if known_prices:
                total_price = round(sum(known_prices), 2)

        summary_parts: list[str] = []
        if train_codes:
            summary_parts.append(" -> ".join(train_codes))
        if transfer_count:
            summary_parts.append(f"{transfer_count} transfer")

        options.append(
            TransportOption(
                transport_type="train",
                from_name=from_name,
                to_name=to_name,
                departure_time=departure_time,
                arrival_time=arrival_time,
                duration_minutes=duration_minutes,
                price=PriceInfo(amount=total_price, currency="CNY", description=None) if total_price is not None else None,
                transfer_count=transfer_count,
                train_code=" -> ".join(train_codes) if train_codes else None,
                summary=" | ".join(summary_parts) if summary_parts else None,
            )
        )

    options.sort(
        key=lambda item: (
            item.duration_minutes if item.duration_minutes is not None else 10**9,
            item.transfer_count if item.transfer_count is not None else 10**9,
            item.price.amount if item.price and item.price.amount is not None else 10**9,
        )
    )
    return options[:5]


def _extract_interline_segments(row: dict[str, Any]) -> list[dict[str, Any]]:
    direct_keys = ("segments", "details", "trains", "legs", "items", "routes", "train_list")
    for key in direct_keys:
        value = row.get(key)
        if isinstance(value, list):
            segments = [item for item in value if isinstance(item, dict) and _looks_like_segment(item)]
            if segments:
                return segments

    if _looks_like_segment(row):
        return [row]

    for value in row.values():
        if isinstance(value, list):
            segments = [item for item in value if isinstance(item, dict) and _looks_like_segment(item)]
            if segments:
                return segments
    return []


def _looks_like_segment(item: dict[str, Any]) -> bool:
    return any(key in item for key in ("start_time", "departure_time", "arrive_time", "arrival_time")) and any(
        key in item for key in ("from_station", "fromStation", "to_station", "toStation")
    )


def _pick_segment_value(item: dict[str, Any], *keys: str) -> Any | None:
    for key in keys:
        value = item.get(key)
        if value not in (None, ""):
            return value
    return None


def _duration_minutes_from_text(value: Any) -> int | None:
    if not isinstance(value, str) or ":" not in value:
        return None
    try:
        hh, mm = value.split(":", 1)
        return int(hh) * 60 + int(mm)
    except Exception:
        return None


def _duration_minutes_from_times(start: Any, end: Any) -> int | None:
    if not isinstance(start, str) or not isinstance(end, str):
        return None
    try:
        start_dt = datetime.strptime(start, "%H:%M")
        end_dt = datetime.strptime(end, "%H:%M")
        if end_dt < start_dt:
            end_dt += timedelta(days=1)
        return int((end_dt - start_dt).total_seconds() // 60)
    except Exception:
        return None


def _extract_total_price(item: dict[str, Any]) -> float | None:
    for key in ("total_price", "price", "min_price", "amount"):
        amount = _safe_float(item.get(key))
        if amount is not None:
            return amount

    prices = item.get("prices")
    if isinstance(prices, list):
        for entry in prices:
            if not isinstance(entry, dict):
                continue
            amount = _safe_float(entry.get("price"))
            if amount is not None:
                return amount
    return None


def parse_weather_payload(payload: dict[str, Any], departure_date: str, days: int) -> dict[str, Any]:
    forecasts = payload.get("forecasts") or []
    normalized: list[dict[str, Any]] = []
    try:
        start = datetime.strptime(departure_date, "%Y-%m-%d")
    except Exception:
        start = None

    for forecast in forecasts:
        date_str = forecast.get("date")
        if not date_str:
            continue
        try:
            current = datetime.strptime(date_str, "%Y-%m-%d")
        except Exception:
            continue
        normalized.append(
            {
                "date": date_str,
                "weather": f"{forecast.get('dayweather', '')}/{forecast.get('nightweather', '')}".strip("/"),
                "temperature_range": f"{forecast.get('nighttemp', '')}-{forecast.get('daytemp', '')}℃",
                "date_obj": current,
                "daytemp": _safe_int(forecast.get("daytemp")),
            }
        )

    normalized.sort(key=lambda item: item["date_obj"])
    selected: list[dict[str, Any]] = []
    exact_match = False
    tips: list[str] = []

    if start is not None:
        end = start + timedelta(days=days)
        exact_selected = [item for item in normalized if start <= item["date_obj"] < end]
        if exact_selected:
            selected = exact_selected[:days]
            exact_match = True

    if not selected and normalized:
        if start is not None:
            future_or_same = [item for item in normalized if item["date_obj"] >= start]
            selected = future_or_same[:days] if future_or_same else normalized[-min(days, len(normalized)) :]
            requested_end = (start + timedelta(days=max(days - 1, 0))).strftime("%Y-%m-%d")
            tips.append(
                f"当前天气工具仅返回 {normalized[0]['date']} 至 {normalized[-1]['date']} 的预报，未完整覆盖 {departure_date} 至 {requested_end}。"
            )
            tips.append("建议临近出发前再次查询目的地天气。")
        else:
            selected = normalized[:days]

    summary_parts = [f"{item['date']} {item['weather']} {item['temperature_range']}" for item in selected[:days]]
    summary = "；".join(summary_parts) if summary_parts else ""
    if tips and summary:
        summary = f"{tips[0]} 可参考最近可用天气：{summary}"

    for item in selected:
        weather = str(item.get("weather") or "")
        daytemp = item.get("daytemp")
        if any(keyword in weather for keyword in ("雨", "雷")):
            tips.append(f"{item['date']} 可能有降雨，建议带伞。")
        if isinstance(daytemp, int) and daytemp >= 33:
            tips.append(f"{item['date']} 白天较热，注意防晒和补水。")

    return {
        "city": payload.get("city"),
        "summary": summary,
        "daily": [
            {
                "date": item["date"],
                "weather": item["weather"],
                "temperature_range": item["temperature_range"],
            }
            for item in selected
        ],
        "tips": list(dict.fromkeys(tips)),
        "exact_match": exact_match,
    }


def parse_weather_text(text: str) -> dict[str, Any]:
    cleaned = (text or "").strip()
    if not cleaned:
        return {}
    return {
        "city": None,
        "summary": cleaned[:300],
        "daily": [],
        "tips": [],
    }


def parse_poi_text_to_candidates(text: str, destination: str) -> list[PoiInfo]:
    data = _extract_json(text)
    if isinstance(data, dict) and isinstance(data.get("pois"), list):
        seen: set[str] = set()
        pois: list[PoiInfo] = []
        for item in data["pois"]:
            if not isinstance(item, dict):
                continue
            name = _normalize_poi_name(str(item.get("name") or ""))
            if not name or name in seen:
                continue
            if len(name) < 2 or len(name) > 40:
                continue
            if any(keyword in name for keyword in ("售票处", "游客服务中心", "公共厕所")):
                continue
            seen.add(name)
            photos = item.get("photos") or {}
            image_url = photos.get("url") if isinstance(photos, dict) else None
            pois.append(
                PoiInfo(
                    name=name,
                    address=item.get("address"),
                    description=None,
                    source="amap_mcp",
                    rating=None,
                    images=[image_url] if isinstance(image_url, str) and image_url else [],
                    category=_amap_typecode_to_category(str(item.get("typecode") or "")),
                    visit_duration_hours=None,
                    tags=[],
                )
            )
        if pois:
            return pois[:8]

    cleaned = _strip_markdown_noise(text)
    candidates: list[str] = []

    markdown_links = re.findall(r"\[([^\]]+)\]\(", cleaned)
    candidates.extend(markdown_links)

    title_matches = re.findall(r"(?:^|\n)(?:###\s*\*\*|\*\*|-\s*\*\*)([^*\n]{2,30})(?:\*\*)?", cleaned)
    candidates.extend(item.strip() for item in title_matches)

    seen: set[str] = set()
    pois: list[PoiInfo] = []
    for raw_name in candidates:
        name = _normalize_poi_name(raw_name)
        if not name or name in seen:
            continue
        if len(name) < 2 or len(name) > 30:
            continue
        if any(keyword in name for keyword in ("推荐", "两日游", "总结", "建议", "亮点", "理由")):
            continue
        seen.add(name)
        pois.append(
            PoiInfo(
                name=name,
                address=None,
                description=None,
                source="amap_mcp",
                rating=None,
                category=None,
                visit_duration_hours=None,
                tags=[],
            )
        )

    return pois[:8]


def _amap_typecode_to_category(typecode: str) -> str | None:
    if not typecode:
        return None
    if typecode.startswith("11"):
        return "景点"
    if typecode.startswith("14"):
        return "博物馆/展馆"
    if typecode.startswith("07"):
        return "服务设施"
    return None


def parse_hotel_text_to_candidates(text: str) -> list[HotelInfo]:
    data = _extract_json(text)
    cleaned = data.get("data") if isinstance(data, dict) and isinstance(data.get("data"), str) else text
    cleaned = _strip_markdown_noise(cleaned)
    blocks = re.split(r"\n\s*\d+\.\s*", cleaned)
    hotels: list[HotelInfo] = []

    for block in blocks:
        block = block.strip()
        if not block:
            continue

        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue

        first_line = lines[0]
        if not any(keyword in first_line for keyword in ("酒店", "宾馆", "客栈", "民宿")):
            continue

        name = _clean_hotel_name(first_line)
        price_match = re.search(r"[¥￥]\s*([0-9]+(?:\.[0-9]+)?)\s*/晚", block)
        star_match = re.search(r"⭐\s*([0-9.]+)", block)
        address_match = re.search(r"📍\s*(.+)", block)
        desc_match = re.search(r"💬\s*(.+)", block)
        tag_match = re.search(r"🏷️\s*(.+)", block)

        hotels.append(
            HotelInfo(
                name=name,
                address=address_match.group(1).strip() if address_match else None,
                description=desc_match.group(1).strip() if desc_match else None,
                source="hotel_mcp",
                rating=None,
                price_per_night=PriceInfo(
                    amount=_safe_float(price_match.group(1)) if price_match else None,
                    currency="CNY",
                    description=(price_match.group(0).strip() if price_match else None),
                )
                if price_match
                else None,
                star_rating=(f"{star_match.group(1)}星" if star_match else None),
                hotel_tags=[tag_match.group(1).strip()] if tag_match else [],
            )
        )

    hotels.sort(
        key=lambda item: item.price_per_night.amount
        if item.price_per_night and item.price_per_night.amount is not None
        else 10**9
    )

    deduped: list[HotelInfo] = []
    seen_names: set[str] = set()
    for hotel in hotels:
        if not hotel.name or hotel.name in seen_names:
            continue
        seen_names.add(hotel.name)
        deduped.append(hotel)
    return deduped[:5]


def parse_food_text_to_candidates(text: str) -> list[FoodInfo]:
    data = _extract_json(text)
    candidate_texts: list[str] = []
    if isinstance(data, dict):
        answer = data.get("answer")
        if isinstance(answer, str) and answer.strip():
            candidate_texts.append(answer)
        results = data.get("results")
        if isinstance(results, list):
            for item in results[:5]:
                if not isinstance(item, dict):
                    continue
                title = item.get("title")
                content = item.get("content")
                if isinstance(title, str) and title.strip():
                    candidate_texts.append(title)
                if isinstance(content, str) and content.strip():
                    candidate_texts.append(content)

    cleaned = "\n".join(candidate_texts) if candidate_texts else _strip_markdown_noise(text)
    if not cleaned.strip():
        return []

    raw_candidates: list[str] = []
    for line in cleaned.splitlines():
        line = line.strip()
        if not line:
            continue
        line = re.sub(r"^[\-\*\d\.\s、]+", "", line).strip()
        if not line:
            continue
        raw_candidates.extend(part.strip() for part in re.split(r"[、,，/；;]", line) if part.strip())

    foods: list[FoodInfo] = []
    seen: set[str] = set()
    for raw_name in raw_candidates:
        name = _normalize_food_name(raw_name)
        if not name or name in seen:
            continue
        if len(name) < 2 or len(name) > 20:
            continue
        if any(keyword in name for keyword in ("美食", "推荐", "菜名", "小吃", "食物", "查询", "未查询到", "{\"", "\"query\"", "\"answer\"")):
            continue
        seen.add(name)
        foods.append(
            FoodInfo(
                name=name,
                description=None,
                source="food_agent",
                recommended_dishes=[],
            )
        )
    return foods[:10]


def parse_amap_geo_payload(text: str) -> list[dict[str, Any]]:
    data = _extract_json(text)
    if isinstance(data, dict) and isinstance(data.get("geocodes"), list):
        return data["geocodes"]
    if isinstance(data, dict) and isinstance(data.get("return"), list):
        return data["return"]
    if isinstance(data, list):
        return data
    return []


def select_best_geo(geo_items: list[dict[str, Any]], preferred_city: str | None = None) -> GeoPoint | None:
    if not geo_items:
        return None
    ranked = geo_items
    if preferred_city:
        ranked = sorted(geo_items, key=lambda item: 0 if preferred_city in (item.get("city") or "") else 1)
    location = ranked[0].get("location")
    if not location or "," not in location:
        return None
    lng, lat = location.split(",")
    return GeoPoint(longitude=float(lng), latitude=float(lat))


def parse_distance_payload(text: str) -> dict[str, Any] | None:
    data = _extract_json(text)
    if isinstance(data, dict):
        results = data.get("results") or data.get("distance_results")
        if isinstance(results, list) and results:
            item = results[0]
            return {
                "distance_meters": _safe_int(item.get("distance")),
                "duration_minutes": round((_safe_int(item.get("duration")) or 0) / 60) if item.get("duration") else None,
            }
    return None


def _normalize_poi_name(name: str) -> str:
    normalized = name.strip()
    normalized = re.sub(r"^[#*\-\s]+", "", normalized)
    normalized = normalized.strip("[]（）()")
    normalized = normalized.split("]")[0]
    normalized = normalized.split("（")[0]
    normalized = normalized.split("(")[0]
    normalized = re.sub(r"[：:].*$", "", normalized).strip()
    normalized = normalized.replace("路线", "").replace("推荐", "").strip()
    return normalized


def _strip_markdown_noise(text: str) -> str:
    cleaned = text or ""
    cleaned = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", cleaned)
    cleaned = re.sub(r"https?://\S+", "", cleaned)
    cleaned = cleaned.replace("\r", "")
    return cleaned


def _clean_hotel_name(text: str) -> str:
    name = text.strip()
    name = re.sub(r"^\s*\d+\.\s*", "", name)
    name = re.sub(r"^[^\w\u4e00-\u9fff]+", "", name)
    name = re.sub(r"\s*⭐.*$", "", name)
    return name.strip()


def _normalize_food_name(text: str) -> str:
    value = text.strip()
    value = re.sub(r"^[#*\-\s]+", "", value)
    value = re.sub(r"^[-:：]+", "", value)
    value = re.sub(r"\(.*?\)|（.*?）", "", value).strip()
    value = re.sub(r"[：:].*$", "", value).strip()
    return value
