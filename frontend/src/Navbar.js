function NavBar(){
    return <nav id='nav'>
        <a href='/' className='site-title'>City Hunter</a>
        <ul>
            <li>
                <a href='/about' class='site-link'>About</a>
            </li>
            <li>
                <a href='/usage' class='site-link'>Usage</a>
            </li>
        </ul>
    </nav>
}

export default NavBar
