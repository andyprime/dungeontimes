import core.critters
import core.doodads
import core.time as Time
import definitions.model as model

# delver stuff

class TestDelver:

    def test_delver(self):
        d = core.critters.Delver.random()
        assert type(d) == core.critters.Delver


    def test_attr_stuff(self):

        d = core.critters.Delver.test_delver()

        # test attributes with class bonus involved (+5 to puissance)
        assert d.calc_attr('BEEFINESS') == 10
        assert d.calc_parent('MUSCULARITY') == 11

        d.set_attr('BEEFINESS', 14)

        assert d.calc_attr('BEEFINESS') == 14
        assert d.calc_parent('MUSCULARITY') == 12

        assert d.calc_test_value('BEEFINESS', 'COOL') == 19

        d.add_move(model.Moves.find('REGIMEN'))

        assert d.calc_attr('AEROBICISM') == 15
        assert d.calc_parent('MUSCULARITY') == 13
        assert d.calc_test_value('BEEFINESS', 'AEROBICISM') == 21

    def test_advancement(self):

        d = core.critters.Delver.test_delver()

        assert not d.can_advance()

        d.apply_xp(20)

        assert d.can_advance()

        pre_advance = d.attr.copy()        
        raises = d.advance()

        assert len(raises) == 2

        # verify that two attributes changed
        c = 0
        for name, value in d.attr.items():
            if pre_advance[name] != value:
                c += 1

        assert c == 2

    def test_conditions(self):

        d = core.critters.Delver.test_delver()

        cold = model.Condition.find('COLD')

        d.apply_condition(cold)

        assert len(d.conditions) == 1

        assert d.calc_attr('BEEFINESS') == 8
        assert d.calc_attr('COOL') == 8

        d.heal_condition('rest')

        assert len(d.conditions) == 0

        dep = model.Condition.find('DEPRESSED')
        d.apply_condition(dep)

        # recall SL has +5 bravado
        assert d.calc_attr('BRAVADO') == 9
        assert d.calc_attr('DISAFFECTION') == 15

        d.heal_condition('any')

        assert len(d.conditions) == 0

        sprain = model.Condition.find('SPRAIN')
        d.apply_condition(cold)
        d.apply_condition(sprain)

        assert len(d.conditions) == 2

        d.heal_condition('rest', 1)

        assert len(d.conditions) == 1

    def test_business(self):
        d = core.critters.Delver.test_delver()

        assert not d.is_busy()
        assert d.is_ready()

        # for now just test the non-random todos
        d.conditions.append(model.Condition.random())
        d.apply_xp(1000)
        d.give(core.doodads.Valuable.generate())

        td = d.generate_todos()
        assert len(td) == 1
        assert td[0].action == 'medicate'

        d.todo.clear()
        d.heal_condition('any')
        td = d.generate_todos()
        assert td[0].action == 'advance'

        d.todo.clear()
        d.advance()
        td = d.generate_todos()
        assert td[0].action == 'offload'

class TestBand:

    def test_business(self):
        band = core.critters.Band()

        for i in range(4):
            band.members.append(core.critters.Delver.random())

        assert band.is_ready()
        assert not band.is_busy()

        # these don't actually need to be real dungeons yet
        fake_dungeons = [1, 2, 3, 4]
        td = band.generate_todos(fake_dungeons, 1.0)
        assert len(td) == 1
        assert td[0].action == 'plan'

        assert band.is_busy()
        assert not band.is_ready()

        # all three things have to be addressed for the band to be ready again
        # set a valid last expedition time
        band.last_exp = 1
        assert not band.is_ready()

        # move the clock past the expedition delay
        Time.clock.advance(Time.clock.now + Time.TIME_MAP['exp_delay'] * 2)
        assert not band.is_ready()

        # remove any existing todos
        band.todo.clear()

        assert band.is_ready()