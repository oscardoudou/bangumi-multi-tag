function NavBar(){
    return <nav id='nav'>
        <a href='/' className='site-title'>City Hunter</a>
        <ul>
            <li>
                <a href='/about' class='top'>About</a>
            </li>
            <li>
                <a href='/usage' class='top'>Usage</a>
            </li>
        </ul>
    </nav>
}

export default NavBar
