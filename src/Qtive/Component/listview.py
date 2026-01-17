from PySide6.QtWidgets import (
    QListView,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QStyle,
)
from PySide6.QtGui import QPainter, QFont, QFontMetrics, QPalette, QTextLayout
from PySide6.QtCore import (
    Qt,
    QRect,
    QPoint,
    QSortFilterProxyModel,
    QAbstractListModel,
    Signal,
    QSize,
    QObject,
    QModelIndex,
    QEvent,
)
from ..Props.visual import Width, Height, AspectRatio, Alignment, FontSize
from ..Props.content import Attributes, Filter, Items, Index
from ..Props.events import OnClick, OnDoubleClick, OnEnterPress, OnRightClick
from .interfaces import Interactive, Component, Static, Floating
from .helpers import create_font, image_or_svg_to_pixmap
from typing import Literal


class ListRoles:
    LabelRole = Qt.UserRole + 1
    SupportingRole = Qt.UserRole + 2
    ImageRole = Qt.UserRole + 3
    RawRole = Qt.UserRole + 10


class ListModel(QAbstractListModel):
    def __init__(self, items=None, parent=None):
        super().__init__(parent)
        self._items: list[dict] = items or []

    def rowCount(self, parent=QModelIndex()):
        return len(self._items)

    def data(self, index, role):
        if not index.isValid():
            return None

        item = self._items[index.row()]

        if role == ListRoles.LabelRole:
            return item.get("label")
        if role == ListRoles.SupportingRole:
            return item.get("supporting")
        if role == ListRoles.ImageRole:
            return item.get("image")
        if role == ListRoles.RawRole:
            return item

        return None

    def set_items(self, items: list[dict]):
        self.beginResetModel()
        self._items = items
        self.endResetModel()


class ListFilterProxy(QSortFilterProxyModel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.filter_role = ListRoles.LabelRole
        self.setFilterCaseSensitivity(Qt.CaseInsensitive)

    def set_filter_by(self, mode: Literal["label", "supporting"]):
        match mode:
            case "label":
                self.filter_role = ListRoles.LabelRole
            case "supporting":
                self.filter_role = ListRoles.SupportingRole
        self.invalidateFilter()

    def filterAcceptsRow(self, row, parent):
        if not self.filterRegularExpression().pattern():
            return True

        index = self.sourceModel().index(row, 0, parent)
        value = self.sourceModel().data(index, self.filter_role)
        if not value:
            return False

        return self.filterRegularExpression().match(str(value)).hasMatch()


class DelegateMetrics:
    def __init__(self, font: QFont):
        self.base = QFontMetrics(font).height()
        self.v_margin = int(self.base * 0.2)
        self.h_margin = int(self.base * 0.6)
        self.ol_image = int(self.base * 1.3)
        self.tl_image = int(self.base * 2.3)


class RichListDelegate(QStyledItemDelegate):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.metrics: DelegateMetrics | None = None
        self.max_lines = None

    def set_metrics(self, metrics: DelegateMetrics):
        self.metrics = metrics

    def set_max_lines(self, lines: int):
        self.max_lines = lines

    def _pixmap_from_source(self, option, size, source):
        if not source:
            return None

        class _FakeComponent:
            def __init__(self, widget):
                self._widget = widget

            def palette(self):
                return self._widget.palette()

            def width(self):
                return size

            def height(self):
                return size

        fake = _FakeComponent(option.widget)
        return image_or_svg_to_pixmap(fake, source)

    def draw_multiline_elided_text(
        self,
        painter: QPainter,
        rect: QRect,
        text: str,
        max_lines: int | None,
        line_height: int,
    ):
        if max_lines is None:
            painter.drawText(
                rect,
                Qt.TextWordWrap | Qt.AlignLeft | Qt.AlignTop,
                text,
            )
            return

        fm = painter.fontMetrics()
        layout = QTextLayout(text, painter.font())
        layout.beginLayout()

        y = rect.top()
        lines = []
        r_lines = []

        while True:
            line = layout.createLine()
            if not line.isValid():
                break

            line.setLineWidth(rect.width())
            if not len(lines) >= max_lines:
                lines.append(line)

            r_lines.append(line)

        layout.endLayout()

        for i, line in enumerate(lines):
            line_y = y + i * line_height

            if i == max_lines - 1:
                # Última línea → elide
                text_start = line.textStart()
                text_length = line.textLength()
                chunk = text[text_start : text_start + text_length]
                elided = fm.elidedText(chunk, Qt.ElideRight, rect.width())
                if (not elided.endswith("...")) and (len(r_lines) > max_lines):
                    elided += "..."
                    while fm.horizontalAdvance(elided) > rect.width():
                        elided = elided[:-4]
                        elided += "..."

                painter.drawText(
                    QRect(rect.left(), line_y, rect.width(), line_height),
                    Qt.AlignLeft | Qt.AlignTop,
                    elided,
                )
            else:
                line.draw(painter, QPoint(rect.left(), line_y))

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index):
        metrics = self.metrics
        if not metrics:
            return

        painter.save()
        painter.setFont(option.font)

        style = option.widget.style()
        style.drawPrimitive(
            QStyle.PE_PanelItemViewItem,
            option,
            painter,
            option.widget,
        )

        try:
            rect = option.rect

            if option.state & QStyle.State_Selected:
                painter.setPen(option.palette.color(QPalette.HighlightedText))
            else:
                painter.setPen(option.palette.color(QPalette.Text))

            label = index.data(ListRoles.LabelRole)
            supporting = index.data(ListRoles.SupportingRole)
            image = index.data(ListRoles.ImageRole)

            x = rect.x() + metrics.h_margin
            w = rect.width() - (metrics.h_margin * 2)
            fm = painter.fontMetrics()

            # --- image ---
            if image:
                img_size = metrics.tl_image if supporting else metrics.ol_image
                pix = self._pixmap_from_source(option, img_size, image)
                if pix:
                    painter.drawPixmap(x, rect.y() + metrics.v_margin, pix)
                    x += img_size + metrics.h_margin
                    w -= img_size + metrics.h_margin

            # === CASE: TWO LINES ===
            if supporting:
                content_top = rect.y() + metrics.v_margin
                content_bottom = rect.bottom() - metrics.v_margin
                content_height = content_bottom - content_top

                y = (
                    rect.y()
                    + int((metrics.tl_image + metrics.v_margin) / 2)
                    - metrics.base
                )

                if label:
                    label_rect = QRect(x, y, w, metrics.base)
                    elided = fm.elidedText(
                        label,
                        Qt.ElideRight,
                        label_rect.width(),
                    )

                    painter.drawText(
                        label_rect,
                        Qt.AlignLeft | Qt.AlignVCenter,
                        elided,
                    )
                    y += metrics.base

                new_font = option.font
                new_font.setWeight(QFont.Weight.Normal)
                painter.setFont(new_font)

                self.draw_multiline_elided_text(
                    painter=painter,
                    rect=QRect(x, y, w, content_height - (y - content_top)),
                    text=supporting,
                    max_lines=self.max_lines,
                    line_height=metrics.base,
                )

            # === CASE: ONE LINE ===
            elif label:
                y = rect.y() + (rect.height() - metrics.base) // 2
                label_rect = QRect(x, y, w, metrics.base)
                elided = fm.elidedText(
                    label,
                    Qt.ElideRight,
                    label_rect.width(),
                )

                painter.drawText(
                    label_rect,
                    Qt.AlignLeft | Qt.AlignVCenter,
                    elided,
                )

        finally:
            painter.restore()

    def sizeHint(self, option, index):
        metrics = self.metrics
        if not metrics:
            return QSize(0, 0)

        label = index.data(ListRoles.LabelRole)
        supporting = index.data(ListRoles.SupportingRole)
        image = index.data(ListRoles.ImageRole)
        fm = option.fontMetrics

        # --- ONE LINE ---
        if not supporting:
            height = metrics.base * 2
            return QSize(0, height)

        # --- TWO LINES ---

        text_width = option.widget.contentsRect().size().width() - 14 - metrics.h_margin
        if image:
            text_width -= metrics.tl_image + metrics.h_margin

        if self.max_lines is None:
            supp_rect = fm.boundingRect(
                QRect(0, 0, text_width, 10_000),
                Qt.TextWordWrap,
                supporting,
            )

            content_height = supp_rect.height()
        else:
            content_height = metrics.base * self.max_lines

        if label:
            content_height += metrics.base

        margin = int(metrics.tl_image / 2) + metrics.v_margin - metrics.base

        height = max(
            content_height + margin * 2,
            metrics.tl_image + metrics.v_margin * 2,
        )

        return QSize(0, height)


class ListView(QListView, Component, Static, Interactive):
    enter_pressed = Signal(QObject)
    on_click = Signal(QObject)

    def __init__(self, *args):
        QListView.__init__(self)
        Component.__init__(self)
        Interactive.__init__(self)
        Static.__init__(self)

        self.filter_by = "label"
        self.max_lines = None
        self._current_index = None

        self._model = ListModel()
        self._proxy = ListFilterProxy()
        self._proxy.setSourceModel(self._model)
        self.setModel(self._proxy)

        self.setItemDelegate(RichListDelegate(self))
        self.setMouseTracking(True)

        self.on_click.connect(lambda i: setattr(self, "_current_index", i))

        self.assign_props(args)
        self._first_polish_done = False
        self.installEventFilter(self)

    def eventFilter(self, obj, event):
        et = event.type()

        # Cuando Qt YA CALCULÓ tamaño + QSS + layout
        if et in (QEvent.Polish, QEvent.PolishRequest):
            if not self._first_polish_done and self.context:
                self._first_polish_done = True
                self.propagate_after_resize()
            return False

        # Cuando Qt recalcula el layout del widget
        if et == QEvent.LayoutRequest:
            if self._first_polish_done and self.context:
                self.propagate_after_resize()
            return False

        return False

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._first_polish_done and self.context:
            self.propagate_after_resize()

    def assign_props(self, args):
        for arg in args:
            if isinstance(
                arg,
                (
                    Alignment,
                    Height,
                    Width,
                    AspectRatio,
                    FontSize,
                    Attributes,
                    Filter,
                    Items,
                    OnClick,
                    OnDoubleClick,
                    OnEnterPress,
                    Index,
                    OnRightClick,
                ),
            ):
                self.props[arg.key] = arg.value
            elif isinstance(arg, Floating):
                arg.anchor = self
                self.floatings.append(arg)

        self.font_size = self.props.get("fontsize", 3)

        if items := self.props.get("items"):
            if isinstance(items, list):
                self.add_items(items)
            elif isinstance(items, Signal):
                items.connect(self.add_items)

        if filter := self.props.get("filter"):
            if isinstance(filter, str):
                self.filter(filter)
            elif isinstance(filter, Signal):
                filter.connect(self.filter)

        if attrs := self.props.get("attributes", None):
            if isinstance(attrs, Signal):
                attrs.connect(self.set_attributes)
            elif isinstance(attrs, dict):
                self.set_attributes(attrs)

        if onclick := self.props.get("onclick"):
            self.on_click.connect(lambda i: self.exec_func(onclick, i))

        if ondclick := self.props.get("ondoubleclick"):
            self.doubleClicked.connect(lambda i: self.exec_func(ondclick, i))

        if onenterpress := self.props.get("onenterpress"):
            self.enter_pressed.connect(lambda i: self.exec_func(onenterpress, i))

        if onrclick := self.props.get("onrightclick"):
            self.setContextMenuPolicy(Qt.CustomContextMenu)
            self.customContextMenuRequested.connect(
                lambda p: self.on_right_click(p, onrclick)
            )

        if index := self.props.get("index"):
            if isinstance(index, Signal):
                index.connect(self.set_focus)

    def set_attributes(self, properties: dict):
        for key, value in properties.items():
            self.setter(key, value)

    def setter(self, attr, value):
        match attr:
            case "filter_by":
                self.set_filter_mode(value)
            case "max_lines":
                delegate = self.itemDelegate()
                if isinstance(delegate, RichListDelegate):
                    delegate.set_max_lines(value)

    def set_filter_mode(self, filter_by: Literal["label", "supporting"]):
        self.filter_by = filter_by
        self._proxy.set_filter_by(filter_by)

    def set_focus(self, index: int):
        self.blockSignals(True)
        self.selectionModel().blockSignals(True)
        if index is None or index < 0:
            self.clearSelection()
            self._current_index = None
            self.blockSignals(False)
            self.selectionModel().blockSignals(False)
            return

        src = self._model.index(index, 0)
        proxy = self._proxy.mapFromSource(src)

        if proxy.isValid():
            self.setCurrentIndex(proxy)
            self.setFocus()
            self._current_index = proxy

        self.blockSignals(False)
        self.selectionModel().blockSignals(False)

    def add_items(self, items: list[dict]):
        self.blockSignals(True)
        self.selectionModel().blockSignals(True)
        self._model.set_items(items)
        self.blockSignals(False)
        self.selectionModel().blockSignals(False)

    def _build_item_payload(self, source_index: QModelIndex) -> dict:
        raw = self._model.data(source_index, ListRoles.RawRole)

        if raw is None:
            return {}

        return {
            **raw,  # datos originales
            "index": source_index.row(),  # índice automático
        }

    def exec_func(self, func, index):
        if not index.isValid():
            return

        source = self._proxy.mapToSource(index)
        payload = self._build_item_payload(source)

        func(payload)

    def filter(self, s: str):
        self.blockSignals(True)
        self.selectionModel().blockSignals(True)
        self._proxy.setFilterFixedString(s)
        self.clearSelection()
        self._current_index = None
        self.blockSignals(False)
        self.selectionModel().blockSignals(False)

    def on_right_click(self, pos, func):
        index = self.indexAt(pos)
        if not index.isValid():
            return

        source = self._proxy.mapToSource(index)
        payload = self._build_item_payload(source)

        func(
            {
                "pos": pos,
                "item": payload,
            }
        )

    def mousePressEvent(self, event):
        # IGNORAR CLIC DERECHO PARA SELECCIÓN
        if event.button() == Qt.RightButton:
            event.ignore()
            return
        super().mousePressEvent(event)
        # Emitir activación manual al hacer clic izquierdo
        index = self.indexAt(event.pos())
        if index.isValid():
            self.on_click.emit(index)

    def keyPressEvent(self, event):
        last_index = self._current_index
        super().keyPressEvent(event)
        if event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
            index = self.currentIndex()
            if index.isValid():
                self.enter_pressed.emit(index)

        if event.key() in (Qt.Key_Up, Qt.Key_Down, Qt.Key_Left, Qt.Key_Right):
            index = self.currentIndex()
            if index.isValid() and index != last_index:
                self.on_click.emit(index)

    def set_size(self, size):
        self.setFixedSize(size)

    def apply_style(self):
        font = create_font(self, self.font_size)
        self.setFont(font)

        metrics = DelegateMetrics(font)
        self.delegate_metrics = metrics

        self.setSpacing(metrics.v_margin)

        delegate = self.itemDelegate()
        if isinstance(delegate, RichListDelegate):
            delegate.set_metrics(metrics)

    def propagate_after_resize(self):
        self.apply_style()
        self.resize_floatings()

    @staticmethod
    def item_dict(
        label: str | None = None,
        supporting: str | None = None,
        image: str | None = None,
        **kwargs,
    ) -> dict:
        item = {"label": label, "supporting": supporting, "image": image}
        item.update(kwargs)
        return item
