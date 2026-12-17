import pytest
from decimal import Decimal as D
from school_result_processor.rules import (
    correct_component, grade_by_percent, corrected_subject_total,
    class_6_8_groups, calculate_gpa, Grade, class_9_component_pass, PolicyError,
)

@pytest.mark.parametrize('before,after', [
    ('0', '0'), ('28.60', '29'), ('29.00','29'), ('29.01','33'),
    ('29.60','33'), ('30','33'), ('31','33'), ('32.99','33'),
    ('37','37'), ('37.80','40'), ('38','40'), ('39.99','40'),
    ('47.2','50'), ('48','50'), ('49.99','50'),
    ('57.4','60'), ('58','60'), ('59.1','60'),
    ('67.8','70'), ('69.4','70'), ('77.2','80'), ('79.6','80'),
    ('88.6','89'), ('89','89'), ('98.2','99'), ('99','99'), ('100','100'),
])
def test_boundary_corrections(before, after):
    assert correct_component(before) == D(after)

@pytest.mark.parametrize('bad', ['-1', 'NaN', 'Infinity'])
def test_invalid_marks_blocked(bad):
    with pytest.raises(PolicyError):
        correct_component(bad)

def test_n_a_and_zero():
    assert correct_component('N/A') is None
    with pytest.raises(PolicyError, match='Blank mark'):
        correct_component('')
    with pytest.raises(PolicyError, match='Blank mark'):
        correct_component('   ')
    with pytest.raises(PolicyError, match='Boolean'):
        correct_component(True)
    assert correct_component('0') == 0

def test_total_no_second_promotion():
    assert corrected_subject_total({'cq': D('54'), 'mcq': D('24'), 'assessment':D('11')},D('100')) == D('89')
    with pytest.raises(PolicyError):
        corrected_subject_total({'cq': D('50'), 'mcq': D('10')},D('50'))

def test_grades():
    assert grade_by_percent(D('49'),D('150')).letter == 'F'
    assert grade_by_percent(D('50'),D('150')).letter == 'D'
    assert grade_by_percent(D('16.5'),D('50')).letter == 'D'
    assert grade_by_percent(D('80'),D('100')).point == 5

def test_gpa_fail_overall():
    assert calculate_gpa([Grade('A+',D(5)),Grade('F',D(0))]) == 0
    assert calculate_gpa([Grade('A+',D(5)),Grade('A-',D('3.5'))]) == D('4.25')

def test_gpa_half_even_matches_source():
    assert calculate_gpa([Grade('A+',D('5'))] * 5 + [Grade('A',D('4'))] * 3) == D('4.62')  # 37/8 = 4.625
    assert calculate_gpa([Grade('A+',D('5'))] * 2 + [Grade('C',D('2'))] * 2 + [Grade('B',D('3'))] * 4) == D('3.25')

def test_class9_separate_components():
    assert class_9_component_pass({'cq':D(17),'mcq':D(8),'practical':D(8)},'science_practical')[0]
    assert class_9_component_pass({'cq':D(16),'mcq':D(25),'practical':D(25)},'science_practical') == (False,['cq'])
    assert class_9_component_pass({'cq':D(23),'mcq':D(10)},'humanities_business')[0]
    assert not class_9_component_pass({'cq':D(22),'mcq':D(30)},'humanities_business')[0]
