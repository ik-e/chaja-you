"""Reproduce the actual Kmong React Select timetable dependency offline."""
import os
import pytest
from playwright.sync_api import Error, sync_playwright
from app.adapters.browser.writer import _apply_input, _selected_combobox
from app.adapters.browser.write_plan import (
    PlannedInput, _kmong_edit_order, _kmong_add_selector,
)


DAY = 'xpath=(//*[@id="TIMETABLE"]//div[label[starts-with(normalize-space(.),"요일")]]//input[@role="combobox"])[{index}]'
START = DAY + '/following::div[label[starts-with(normalize-space(.),"시간")]][1]//input[@role="combobox"]'
END = DAY + '/following::div[label[starts-with(normalize-space(.),"시간")]][2]//input[@role="combobox"]'


def field(index, number, value):
    selector = [DAY, START, END][number - 5].replace("{index}", str(index))
    return PlannedInput(selector, value, f"KMONG-P08.5-F{number:02}",
                        add_selector='css=#TIMETABLE button:has-text("추가")' if number == 5 else None)


def test_detail_order_and_no_dependent_row_add():
    prior = [field(2, 7, "19:00"), field(1, 7, "19:00"), field(2, 5, "화"),
             field(1, 6, "18:00"), field(2, 6, "18:00"), field(1, 5, "월"),
             PlannedInput("#p", "100", "KMONG-P08.3.1-F04"),
             PlannedInput("#description", "description", "KMONG-P08.2-F01"),
             PlannedInput("#curriculum", "curriculum", "KMONG-P08.5-F04")]
    expected = ["KMONG-P08.2-F01", "KMONG-P08.3.1-F04", "KMONG-P08.5-F04",
                "KMONG-P08.5-F05", "KMONG-P08.5-F06", "KMONG-P08.5-F07",
                "KMONG-P08.5-F05", "KMONG-P08.5-F06", "KMONG-P08.5-F07"]
    ordered = sorted(prior, key=_kmong_edit_order)
    assert [x.field_id for x in ordered] == expected
    assert [x.selector for x in ordered[-6:]] == [
        field(i, n, "x").selector for i in [1, 2] for n in [5, 6, 7]
    ]
    page = {"items": [{"locator": {"fixed": 'css=#TIMETABLE button:has-text("추가")'},
                       "actions": [{"type": "CLICK"}]}]}
    assert _kmong_add_selector(page, DAY)
    assert _kmong_add_selector(page, START) is None
    assert _kmong_add_selector(page, END) is None


HTML = """
<section id="TIMETABLE"><button>추가</button><div id="rows"></div></section>
<script>
let rows=0; window.attemptedEnd=0; window.addedRows=0;
const root=document.querySelector('#TIMETABLE');
function add() {
  rows++; window.addedRows++;
  let row=document.createElement('div');
  for (let i=0;i<3;i++){
    let wrap=document.createElement('div');
    let label=document.createElement('label'); label.innerText=i===0?'요일':'시간';
    let box=document.createElement('div');box.style.cssText='width:150px;height:32px;border:1px solid';
    let value=document.createElement('div');value.className='mock-singleValue';box.appendChild(value);
    let input=document.createElement('input');input.id='react-select-'+(rows*10+i)+'-input';
    input.setAttribute('role','combobox');input.setAttribute('aria-expanded','false');
    input.setAttribute('aria-readonly','true');input.style='position:absolute; opacity:0; width:1px;height:1px';
    box.appendChild(input);wrap.append(label,box);row.appendChild(wrap);
    box.onclick=()=>{
      if(input.getAttribute('aria-expanded')==='true')return;
      input.setAttribute('aria-expanded','true');
      let menu=document.createElement('div');menu.style='border:1px solid;width:150px;background:white';
      menu.id=input.id.replace('-input','-listbox');menu.setAttribute('role','listbox');
      input.setAttribute('aria-controls',menu.id);
      const choices=i===0?['월','화']:i===1?['18:00','18:30']:['18:30','19:00'];
      for(let j=0;j<choices.length;j++){
        let opt=document.createElement('div');opt.setAttribute('role','option');
        opt.id=input.id.replace('-input','-option-'+j);opt.innerText=choices[j];opt.style='height:28px';
        opt.onclick=()=>{
          value.innerText=choices[j];input.setAttribute('aria-expanded','false');menu.remove();
          // Real observed failure: first end selection is reset to the earlier
          // default on a delayed dependent re-render. The second exact choice sticks.
          if(i===2 && choices[j]==='19:00' && ++window.attemptedEnd===1){
            setTimeout(()=>value.innerText='18:30',150);
          }
        };menu.appendChild(opt);
      }
      if(i!==0){
        const search=document.createElement('input');search.type='text';
        menu.prepend(search);wrap.appendChild(menu);
      }else row.appendChild(menu);
    };
  }
  document.querySelector('#rows').appendChild(row);
}
root.querySelector('button').onclick=add;
</script>
"""


def test_reactive_end_value_is_verified_and_corrected_once():
    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(channel=os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None, headless=True)
        except Error:
            pytest.skip("test browser unavailable")
        page = browser.new_page()
        page.set_content(HTML)
        for idx, day in [(1, "월"), (2, "화")]:
            for num, value in [(5, day), (6, "18:00"), (7, "19:00")]:
                item = field(idx, num, value)
                assert _apply_input(page, item, None), item.field_id
                assert _selected_combobox(page.locator(item.selector)) == value
        assert page.evaluate("window.addedRows") == 2
        assert page.evaluate("window.attemptedEnd") == 3
        assert [_selected_combobox(page.locator(field(i, n, "x").selector))
                for i in [1, 2] for n in [5, 6, 7]] == ["월", "18:00", "19:00", "화", "18:00", "19:00"]
        browser.close()


def test_missing_dependent_control_does_not_append_row():
    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(channel=os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None, headless=True)
        except Error:
            pytest.skip("test browser unavailable")
        page = browser.new_page()
        page.set_content(HTML)
        # An incorrect time binding that resolves into a different row must stop.
        assert _apply_input(page, field(1, 5, "월"), None)
        page.evaluate("document.querySelectorAll('#rows input')[1].closest('div').parentElement.remove()")
        assert not _apply_input(page, field(1, 6, "18:00"), None)
        assert page.evaluate("window.addedRows") == 1
        browser.close()
