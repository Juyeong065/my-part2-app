import streamlit as st
import uuid
from typing import Dict, List, TypedDict

# ==============================================================================
# 상 수 (Constants)
# ==============================================================================
APP_TITLE = "🎯 Antigravity To-Do App"
APP_SUBTITLE = "Streamlit으로 관리하는 스마트한 하루 할 일 목록"
COLUMN_RATIOS = [0.08, 0.48, 0.32, 0.12]  # 체크박스, 내용, 중요도, 삭제버튼 비율

# ==============================================================================
# 타 입 정의 (Type Definitions)
# ==============================================================================
class TodoItem(TypedDict):
    id: str
    task: str
    completed: bool
    priority: int  # 중요도 (0 ~ 5)

# ==============================================================================
# 비즈니스 로직 함수 (Business Logic)
# ==============================================================================
def init_session_state() -> None:
    """세션 상태(st.session_state)의 할 일 목록 데이터를 초기화합니다."""
    if "todos" not in st.session_state:
        st.session_state.todos = []

def add_todo(task: str) -> None:
    """새로운 할 일을 목록에 추가합니다. 기본 중요도는 0입니다.
    
    Args:
        task: 추가할 할 일 텍스트
    """
    clean_task = task.strip()
    if not clean_task:
        return
    
    new_todo: TodoItem = {
        "id": str(uuid.uuid4()),
        "task": clean_task,
        "completed": False,
        "priority": 0
    }
    st.session_state.todos.append(new_todo)

def update_todo_status(todo_id: str, widget_key: str) -> None:
    """체크박스 위젯의 상태를 세션 데이터 모델에 동기화합니다.
    
    Args:
        todo_id: 상태를 업데이트할 To-Do 아이템의 ID
        widget_key: 변경을 트리거한 실제 위젯의 세션 상태 키
    """
    if widget_key in st.session_state:
        new_status = st.session_state[widget_key]
        for todo in st.session_state.todos:
            if todo["id"] == todo_id:
                todo["completed"] = new_status
                break

def set_todo_priority(todo_id: str, priority: int) -> None:
    """지정된 ID를 가진 할 일의 중요도를 설정합니다.
    
    Args:
        todo_id: 중요도를 수정할 To-Do 아이템의 ID
        priority: 설정할 중요도 값 (0 ~ 5)
    """
    for todo in st.session_state.todos:
        if todo["id"] == todo_id:
            todo["priority"] = priority
            break

def delete_todo(todo_id: str) -> None:
    """지정된 ID를 가진 할 일을 목록에서 삭제하고 관련 세션 상태를 정리합니다.
    
    Args:
        todo_id: 삭제할 To-Do 아이템의 ID
    """
    st.session_state.todos = [t for t in st.session_state.todos if t["id"] != todo_id]
    
    # 탭별로 생성된 모든 체크박스 상태 키 삭제
    for prefix in ["all", "pending", "completed"]:
        widget_key = f"{prefix}_chk_{todo_id}"
        if widget_key in st.session_state:
            del st.session_state[widget_key]

# ==============================================================================
# 스타일링 (Custom CSS)
# ==============================================================================
def inject_custom_css() -> None:
    """UI를 세련되게 만들기 위한 커스텀 CSS를 주입합니다."""
    st.markdown(
        """
        <style>
        /* 메인 컨테이너 패딩 조정 */
        .block-container {
            padding-top: 3rem;
            padding-bottom: 3rem;
            max-width: 850px;
        }
        /* 카드 스타일 효과 */
        div.stMarkdown p {
            font-size: 1.1rem;
        }
        /* 완료된 항목의 텍스트 스타일 (취소선 및 색상 변경) */
        .completed-task {
            text-decoration: line-through;
            color: #888888;
            font-style: italic;
        }
        /* 컬럼 내부 버튼 스타일 최적화 (오밀조밀하게 배치) */
        div[data-testid="column"] button {
            padding: 2px 4px !important;
            min-height: 0px !important;
            height: auto !important;
            border: 1px solid rgba(250, 250, 250, 0.2) !important;
        }
        /* 중요도 조절용 동그라미 버튼을 조금 더 작고 둥글게 */
        div[data-testid="column"] button p {
            font-size: 0.9rem !important;
            margin: 0 !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

# ==============================================================================
# 메인 UI 렌더링 (Main Application)
# ==============================================================================
def main() -> None:
    # 1. 페이지 설정 및 초기화
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon="🎯",
        layout="centered"
    )
    init_session_state()
    inject_custom_css()

    # 2. 타이틀 영역
    st.title(APP_TITLE)
    st.write(APP_SUBTITLE)
    st.markdown("---")

    # 3. 상단 대시보드 (요약 통계)
    todos: List[TodoItem] = st.session_state.todos
    total_count = len(todos)
    completed_count = sum(1 for t in todos if t["completed"])
    pending_count = total_count - completed_count

    col_total, col_completed, col_pending = st.columns(3)
    with col_total:
        st.metric(label="전체 할 일", value=total_count)
    with col_completed:
        st.metric(label="완료된 일", value=completed_count, delta=f"+{completed_count}" if completed_count > 0 else None)
    with col_pending:
        st.metric(label="남은 할 일", value=pending_count, delta=f"-{pending_count}" if pending_count > 0 else None, delta_color="inverse")

    st.markdown("---")

    # 4. 할 일 입력 폼
    with st.form(key="add_todo_form", clear_on_submit=True):
        col_input, col_btn = st.columns([0.8, 0.2])
        with col_input:
            new_task = st.text_input(
                "새로운 할 일을 입력하세요",
                placeholder="예: 매일 물 2L 마시기, 파이썬 공부하기",
                label_visibility="collapsed"
            )
        with col_btn:
            submit_button = st.form_submit_button(label="추가", use_container_width=True)
            
        if submit_button:
            if new_task.strip():
                add_todo(new_task)
                st.rerun()
            else:
                st.warning("내용을 입력해주세요!")

    # 5. 할 일 목록 조회 및 관리 (탭 인터페이스)
    tab_all, tab_pending, tab_completed = st.tabs(["전체 목록", "진행 중", "완료된 항목"])

    # 각 탭에 따른 필터링 정의
    def render_todo_list(filtered_todos: List[TodoItem], tab_name: str) -> None:
        if not filtered_todos:
            st.info("해당하는 할 일이 없습니다. 새로운 할 일을 추가해보세요!")
            return

        for todo in filtered_todos:
            # 개별 항목에 스타일 구분선 적용
            with st.container():
                col_check, col_text, col_pri, col_del = st.columns(COLUMN_RATIOS)
                
                widget_key = f"{tab_name}_chk_{todo['id']}"
                with col_check:
                    # 탭 접두사를 포함한 고유 키로 체크박스 상태 토글
                    st.checkbox(
                        label="Status",
                        value=todo["completed"],
                        key=widget_key,
                        on_change=update_todo_status,
                        args=(todo["id"], widget_key),
                        label_visibility="collapsed"
                    )
                
                with col_text:
                    # 완료 여부에 따라 텍스트 스타일 변경
                    if todo["completed"]:
                        st.markdown(f'<span class="completed-task">{todo["task"]}</span>', unsafe_allow_html=True)
                    else:
                        st.write(todo["task"])
                
                with col_pri:
                    # 5개 동그라미 중요도 선택
                    pri_cols = st.columns(5)
                    current_priority = todo.get("priority", 0)
                    for i in range(1, 6):
                        icon = "●" if current_priority >= i else "○"
                        btn_key = f"{tab_name}_pri_{todo['id']}_{i}"
                        if pri_cols[i-1].button(icon, key=btn_key, help=f"중요도 {i}로 설정"):
                            new_priority = 0 if current_priority == i else i
                            set_todo_priority(todo["id"], new_priority)
                            st.rerun()
                
                with col_del:
                    # 삭제 버튼도 탭 별로 고유한 키 부여
                    if st.button("🗑️", key=f"{tab_name}_del_{todo['id']}", use_container_width=True):
                        delete_todo(todo["id"])
                        st.rerun()

    with tab_all:
        render_todo_list(todos, "all")

    with tab_pending:
        pending_todos = [t for t in todos if not t["completed"]]
        render_todo_list(pending_todos, "pending")

    with tab_completed:
        completed_todos = [t for t in todos if t["completed"]]
        render_todo_list(completed_todos, "completed")

if __name__ == "__main__":
    main()
